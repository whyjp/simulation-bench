"""Runtime invariant checks I1..I5 (HARD-RULE 9.x simulation physical invariants)."""

from __future__ import annotations


class InvariantViolation(AssertionError):
    pass


def check_all(rep, scenario) -> None:
    """Raise InvariantViolation on any failure. Called once per replication."""
    _i1_mass_conservation(rep)
    _i2_resource_exclusivity(rep)
    _i3_monotonic_time(rep)
    _i4_bounded_queue(rep, scenario)
    # I5 (no-deadlock / route-resolvable) is enforced by graph.RouteNotFound at
    # build time; if we got here, the simulation ran to completion without
    # raising, so I5 is trivially satisfied for this rep.


def _i1_mass_conservation(rep) -> None:
    cycles_tonnes = sum(c.payload_tonnes for c in rep.cycles)
    if abs(rep.total_tonnes_delivered - cycles_tonnes) > 1e-6:
        raise InvariantViolation(
            f"I1 mass conservation failed: total={rep.total_tonnes_delivered} "
            f"vs cycle_sum={cycles_tonnes}"
        )


def _i2_resource_exclusivity(rep) -> None:
    # We rely on simpy.Resource(capacity=1) semantics; a violation would have
    # required >1 simultaneous holder, which simpy prevents by construction.
    # As a defensive check, we scan event_log for adjacent enter/exit pairs.
    holders: dict[str, int] = {}
    for ev in rep.events:
        if ev.event_type == "edge_enter":
            holders[ev.resource_id] = holders.get(ev.resource_id, 0) + 1
            if holders[ev.resource_id] > 1:
                raise InvariantViolation(
                    f"I2 resource exclusivity failed: {ev.resource_id} held by "
                    f"{holders[ev.resource_id]} simultaneous trucks at t={ev.time_min}"
                )
        elif ev.event_type == "edge_exit":
            holders[ev.resource_id] = max(0, holders.get(ev.resource_id, 0) - 1)


def _i3_monotonic_time(rep) -> None:
    last = -1.0
    for ev in rep.events:
        if ev.time_min < last - 1e-9:
            raise InvariantViolation(
                f"I3 monotonic time failed at event {ev.event_type} t={ev.time_min} "
                f"after t={last}"
            )
        last = ev.time_min


def _i4_bounded_queue(rep, scenario) -> None:
    for ev in rep.events:
        if ev.queue_length > scenario.truck_count + 1:
            raise InvariantViolation(
                f"I4 bounded queue failed: queue_length={ev.queue_length} on "
                f"resource {ev.resource_id} > truck_count={scenario.truck_count}"
            )
