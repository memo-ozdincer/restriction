import Lean
set_option maxRecDepth 20000
set_option maxHeartbeats 0

namespace JITCert
abbrev Edge := Nat × Nat
def canon (a b : Nat) : Edge := if a ≤ b then (a,b) else (b,a)
def evalEdge (A : Nat → Nat → Bool) (e : Edge) : Bool := A e.1 e.2
def move (q : Nat → Nat) (e : Edge) : Edge := canon (q e.1) (q e.2)

theorem canon_eval (A : Nat → Nat → Bool) (symm : ∀ a b, A a b = A b a)
    (a b : Nat) : evalEdge A (canon a b) = A a b := by
  unfold canon
  split
  · rfl
  · exact symm b a

theorem move_eval (A : Nat → Nat → Bool) (q : Nat → Nat)
    (symm : ∀ a b, A a b = A b a) (auto : ∀ a b, A (q a) (q b) = A a b)
    (e : Edge) : evalEdge A (move q e) = evalEdge A e := by
  unfold move
  rw [canon_eval A symm]
  exact auto e.1 e.2

def iter (q : Nat → Nat) : Nat → Edge → Edge
  | 0, e => e
  | k+1, e => move q (iter q k e)

theorem iter_eval (A : Nat → Nat → Bool) (q : Nat → Nat)
    (symm : ∀ a b, A a b = A b a) (auto : ∀ a b, A (q a) (q b) = A a b)
    (k : Nat) (e : Edge) : evalEdge A (iter q k e) = evalEdge A e := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change evalEdge A (move q (iter q k e)) = evalEdge A e
    rw [move_eval A q symm auto, ih]

theorem propagated_conflict (A : Nat → Nat → Bool) (q : Nat → Nat)
    (symm : ∀ a b, A a b = A b a) (auto : ∀ a b, A (q a) (q b) = A a b)
    (e f : Edge) (k l : Nat) (he : evalEdge A e = true)
    (hf : evalEdge A f = false) (collision : iter q k e = iter q l f) : False := by
  have h : evalEdge A (iter q k e) = evalEdge A (iter q l f) := congrArg (evalEdge A) collision
  rw [iter_eval A q symm auto, iter_eval A q symm auto, he, hf] at h
  contradiction

def get (p : List Nat) (i : Nat) : Nat := p.getD i i
def swap (p : List Nat) (s : Option Edge) : List Nat :=
  match s with
  | none => p
  | some (a,b) => (List.range p.length).map (fun i => get p (if i == a then b else if i == b then a else i))

def pairs (n : Nat) : List Edge :=
  (List.range n).bind (fun i => ((List.range n).filter (fun j => i < j)).map (fun j => (i,j)))

def addUnique (es : List Edge) (e : Edge) : List Edge := if es.contains e then es else e :: es

def expand (q : List Nat) (es : List Edge) : List Edge :=
  es.foldl (fun out e => (List.range 21).foldl
    (fun o k => addUnique o (iter (get q) k e)) out) []

def has (es : List Edge) (a b : Nat) : Bool := es.contains (canon a b)

def cycleWalk (n : Nat) (es : List Edge) (start cur : Nat) (visited : List Nat) : Nat → Bool
  | 0 => has es cur start
  | k+1 => (List.range n).any (fun x =>
      !visited.contains x && has es cur x && cycleWalk n es start x (x::visited) k)

def cyclic (n : Nat) (es : List Edge) (k : Nat) : Bool :=
  (List.range n).any (fun x => cycleWalk n es x x [x] (k-1))

structure Motif where
  init : List Nat
  pos : List Edge
  neg : List Edge
  operands : Edge
  forbidden : List Nat

def paw : Motif := ⟨[2,1,3,0],[(0,1),(0,2),(0,3),(1,2)],[(1,3),(2,3)],(1,3),[]⟩
def p4 : Motif := ⟨[2,3,0,1],[(0,2),(2,3),(1,3)],[(0,1),(0,3),(1,2)],(0,1),[3]⟩
def claw : Motif := ⟨[1,2,0,3],[(0,1),(1,2),(1,3)],[(0,2),(0,3),(2,3)],(0,3),[3,5]⟩

structure Repair where
  n : Nat
  s : Edge
  t : Option Edge
  q : List Nat
  deriving DecidableEq, Repr

def support (s : Edge) (t : Option Edge) : List Nat :=
  [0,1,2,3,s.1,s.2] ++ (match t with | none => [] | some (a,b) => [a,b])

def check (C : Motif) (n : Nat) (endp other x : Nat) (t : Option Edge) : Option Repair :=
  let s := canon endp x
  if x == endp || x == other || !(List.range n).all (fun i => (support s t).contains i) then none else
  let p := C.init ++ (List.range n).drop 4
  let q := swap (swap p (some s)) t
  let base := C.pos ++ [s,canon other x] ++ (match t with | none => [] | some e => [e])
  let ones := expand q base
  let zeros := expand q C.neg
  if ones.any (fun e => zeros.contains e) || C.forbidden.any (cyclic n ones) then none
  else some ⟨n,s,t,q⟩

def survivors (C : Motif) : List Repair :=
  ([4,5,6,7] : List Nat).bind (fun n =>
    [C.operands,(C.operands.2,C.operands.1)].bind (fun (a,b) =>
      (List.range n).bind (fun x =>
        ((none :: (pairs n).map some).filterMap (check C n a b x)))))

def expectedPaw : List Repair :=
  [⟨5,(1,4),some (0,3),[0,4,3,2,1]⟩,
   ⟨5,(0,3),some (1,4),[0,4,3,2,1]⟩]
def expectedP4 : List Repair :=
  [⟨5,(0,4),some (0,2),[0,3,4,1,2]⟩,
   ⟨5,(1,4),some (1,3),[2,1,0,4,3]⟩]
def expectedClaw : List Repair :=
  [⟨4,(0,1),none,[2,1,0,3]⟩,
   ⟨4,(1,3),some (0,1),[3,1,0,2]⟩,
   ⟨5,(0,4),some (0,1),[2,4,0,3,1]⟩,
   ⟨6,(0,1),some (4,5),[2,1,0,3,5,4]⟩,
   ⟨6,(3,4),some (2,5),[1,2,5,4,3,0]⟩,
   ⟨6,(3,5),some (2,4),[1,2,4,5,0,3]⟩]

theorem paw_exact : survivors paw = expectedPaw := by decide
theorem p4_exact : survivors p4 = expectedP4 := by decide
theorem claw_exact : survivors claw = expectedClaw := by decide

#print axioms propagated_conflict
#print axioms paw_exact
#print axioms p4_exact
#print axioms claw_exact
end JITCert
