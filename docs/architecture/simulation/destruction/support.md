# Damage, clusters and support failure

[Destruction](README.md) · [Gallery test](../../../research/rendering-simulation/destruction-scenes.md#b-the-3d-gallery)

**Proposed, unverified.** Keep two structures. The artist's hierarchy groups
leaves into beams, floors and buildings. The support graph connects regions
by load-bearing bonds, including links across clusters and instances.
A bond names its endpoints, interface, material, remaining capacity and
damage history required by its rule. Explicit anchors connect to foundations
or moving supports. A hierarchy parent supplies no implicit support.

## From one hit to a cascade

1. Assign a stable request ID. Map a point, shape or field in a declared
   frame to affected interfaces. For impacts, reduce the manifold to the
   declared per-pair impulse or energy measure once per tick. Distinguish
   new impacts from resting contacts. Sort ties by stable IDs. A retry
   cannot add damage twice.
2. Apply the material law to current state. For the gallery subtract the
   accepted damage from remaining health, clamped at zero. Expose stages
   such as a crack before capacity is exhausted. Keep fatigue, weakening,
   directional resistance and repair explicit per game. Emit a break only
   on a transition.
3. Remove failed bonds in a batch. Find connected components and paths
   to valid anchors. Keep intact subclusters together, split disconnected
   ones and release unsupported islands as compounds. Track membership
   even while moving. Secondary impacts can split them again.
4. Recompute loads on affected surviving connections. Evaluate a wave
   from one snapshot and queue induced failures for their declared tick.
   Revalidate pending failures after other edits. Expose the frontier and
   causes. Pin work order and wave limits. Preserve deferred work across
   saves and report overload if a required deadline cannot be met.

## Which question must the model answer?

Reachability handles lost support. For redistribution, start with explicit
load shares on an acyclic set of support links. Specify how unused capacity,
ties and rounding work. Cyclic load paths need a declared balancing model
or a rejected profile. Never count a floating cycle as anchored.

For a stress claim compare a reduced graph, a full graph and an independent
structural calculation on a frame with pinned spans, stiffness, joints,
supports and loads. Calibrate on the symmetric case. Hold out asymmetric
loads and a removed column. Compare reactions, deflection where supported,
first failing member and load, convergence and cost. Reject a model that
misses the failure sequence or preregistered errors. Treat continuous
deformation and two-way rigid contact as additional capabilities.

[Next · Keep the landing meaningful](rubble.md)
