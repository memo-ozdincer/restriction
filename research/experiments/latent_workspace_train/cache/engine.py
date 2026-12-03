"""Read-only branches of a recurrent causal LM cache, with explicit original token positions."""
from dataclasses import dataclass
import torch


def additive_mask(queries, keys, dtype, forbidden=None):
    # queries and keys contain the uncompacted absolute positions used for RoPE.
    allowed = keys.unsqueeze(0) <= queries.unsqueeze(1)
    if forbidden is not None:
        query_start, lower, upper = forbidden
        blocked = (queries[:, None] >= query_start) & ((keys[None, :] >= lower) & (keys[None, :] < upper))
        allowed = allowed & ~blocked
    return torch.zeros_like(allowed, dtype=dtype).masked_fill_(~allowed, torch.finfo(dtype).min)[None, None]


def cache_bytes(cache):
    tensors = cache.key_cache + cache.value_cache
    storages = {t.untyped_storage().data_ptr(): t.untyped_storage().nbytes() for t in tensors}
    return {"logical": sum(t.numel()*t.element_size() for t in tensors), "physical": sum(storages.values())}


@dataclass
class Prefix:
    kv: object
    logical: torch.Tensor
    next_pos: int
    demo_len: int
    source_end: int


def prefill(model, ids, demo_len, source_end):
    device = next(model.parameters()).device
    x = torch.tensor([ids],device=device)
    seq = torch.arange(x.shape[1],device=device)
    out = model.model(input_ids=x,position_ids=seq[None],cache_position=seq,use_cache=True,
                      attention_mask={'full_attention':additive_mask(seq,seq,model.dtype)})
    kv = out[0].past_key_values
    assert len(kv.key_cache) == model.config.num_hidden_layers * model.model.total_ut_steps
    assert kv.get_seq_length() == len(ids)
    return Prefix(kv,seq,len(ids),demo_len,source_end)


def without_source(prefix):
    keep = prefix.logical[(prefix.logical < prefix.demo_len) | (prefix.logical >= prefix.source_end)]
    out = type(prefix.kv)(max_cache_size=prefix.kv.max_cache_size)
    # index_select allocates distinct compact backing storage (view/slice would retain the original).
    out.key_cache = [t.index_select(2,keep).contiguous() for t in prefix.kv.key_cache]
    out.value_cache = [t.index_select(2,keep).contiguous() for t in prefix.kv.value_cache]
    out._seen_tokens = keep.numel()
    assert out.get_seq_length()==keep.numel()
    expected=len(prefix.logical)-(prefix.source_end-prefix.demo_len)
    assert keep.numel()==expected
    return Prefix(out,keep,prefix.next_pos,prefix.demo_len,prefix.source_end)


def branch(prefix, batch_size):
    # Official cache updates replace tensors by torch.cat; separate list references allow read-only sharing.
    cache=type(prefix.kv)(max_cache_size=prefix.kv.max_cache_size)
    cache.key_cache=[x.expand(batch_size,-1,-1,-1) for x in prefix.kv.key_cache]
    cache.value_cache=[x.expand(batch_size,-1,-1,-1) for x in prefix.kv.value_cache]
    cache._seen_tokens=prefix.logical.numel()
    return cache


def consume(model, prefix, suffix_ids, seal):
    batch=torch.as_tensor(suffix_ids,device=prefix.logical.device)
    pos=torch.arange(prefix.next_pos,prefix.next_pos+batch.shape[1],device=batch.device)
    physical=torch.cat((prefix.logical,pos))
    forbidden=(prefix.next_pos,prefix.demo_len,prefix.source_end) if seal else None
    mask=additive_mask(pos,physical,model.dtype,forbidden)
    result=model(input_ids=batch,past_key_values=branch(prefix,batch.shape[0]),use_cache=True,
                 position_ids=pos[None],cache_position=pos,attention_mask={'full_attention':mask},
                 logits_to_keep=1).logits[:,-1,:]
    assert prefix.kv.get_seq_length()==prefix.logical.numel()
    return result


def monolithic(model, prefix_ids, demo_len, source_end, suffix_ids, seal):
    ids=torch.tensor([prefix_ids+s for s in suffix_ids],device=next(model.parameters()).device)
    pos=torch.arange(ids.shape[1],device=ids.device)
    forbidden=(len(prefix_ids),demo_len,source_end) if seal else None
    mask=additive_mask(pos,pos,model.dtype,forbidden)
    return model(input_ids=ids, use_cache=False, position_ids=pos[None],cache_position=pos,
                 attention_mask={'full_attention':mask},logits_to_keep=1).logits[:,-1,:]
