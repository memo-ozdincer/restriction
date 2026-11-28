"""Same frozen logits across CPU hosts, validates parameter-export roundtrip."""
import os,sys,json
from pathlib import Path
import numpy as np
import jax,jax.numpy as jnp
from flax.serialization import from_bytes
sys.path.insert(0,os.getcwd())
from network import RelativeDualRingActorCritic
from transport import unpack,pad
from ast import literal_eval
net=RelativeDualRingActorCritic(activation="gelu")
dummy=net.init(jax.random.PRNGKey(20261128),jnp.zeros((1,48)))
params=from_bytes(dummy,Path(sys.argv[1]).read_bytes())
roots=[literal_eval(s) for s in Path("data/1190MS.txt").open()][:8]
pi,v=net.apply(params,jnp.array(roots))
np.savez(sys.argv[2],logits=np.array(pi.logits),probs=np.array(pi.probs),value=np.array(v))
print("probe",jax.__version__,jax.devices(),np.__version__,flush=True)
