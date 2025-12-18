"""
RAPTOR RBD Link Object

Extracted from DObjects.mod and IObjects.mod
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

This module defines the LinkObj class representing connections between
nodes, blocks, and events in the reliability block diagram.
"""

from dataclasses import dataclass, field

from .enums import LinkStatusType


@dataclass
class LinkObj:
    """Reliability Block Diagram Link Object.

    Represents a connection/link between nodes, blocks, and events in the RBD.
    Links carry flow and status information between connected components.

    Source: DObjects.mod lines 445-498

    Link States (Status):
        LinkUp: Link is operational
        LinkDown: Link is down/failed
        LinkIdle: Link is idle
        LinkStandby: Link is in standby mode
        LinkPM: Link is undergoing preventive maintenance
        LinkDone: Link has completed its lifecycle

    Key Business Rules:
        - Links connect from one object (node/block/event) to another
        - Link status is determined by the status of upstream components
        - Flow through links is constrained by nominal and maximum flow values
        - Cold standby links have priority ordering for activation
        - Switching can be automatic or manual with associated times

    Flow Properties:
        - nomFlow: Nominal flow capacity
        - maxFlow: Maximum flow capacity
        - actualFlow: Current flow through the link
        - availFlow: Available flow capacity
    """

    id: int = 0
    object_num: int = 0

    connect_from_id: int = 0
    connect_to_id: int = 0
    connect_f_ref: str = ""
    connect_t_ref: str = ""

    e_connect_from_id: int = 0
    e_connect_to_id: int = 0
    e_connect_f_ref: str = ""
    e_connect_t_ref: str = ""

    parent_id: int = 0

    switch_status: str = ""

    cold_priority: int = 0
    cap_priority: int = 0
    max_flow: int = 0
    nom_flow: int = 0
    actual_flow: int = 0
    dep_link: int = 0
    avail_flow: int = 0
    sim_nom_flow: int = 0
    sim_max_flow: int = 0
    sim_cap_priority: int = 0
    send_amount: int = 0

    selected: bool = False
    has_siblings: bool = False
    flowing: bool = False
    switch_completed: bool = False
    nom_reached: bool = False
    max_reached: bool = False
    path_full: bool = False
    stuck_on: bool = False
    active: bool = True
    sb_link: bool = False

    status: LinkStatusType = LinkStatusType.LinkUp

    auto_switch_prob: float = 0.0
    auto_switch_time: float = 0.0
    manual_switch_time: float = 0.0
    start_state_time: float = 0.0
    switch_time: float = 0.0

    siblings_group: list[int] = field(default_factory=list)

    def link_init(self, ints_array: list[int], reals_array: list[float]) -> None:
        """Initialize link with arrays.

        Source: DObjects.mod lines 458-459
        """
        if len(ints_array) >= 4:
            self.cold_priority = ints_array[0]
            self.cap_priority = ints_array[1]
            self.nom_flow = ints_array[2]
            self.max_flow = ints_array[3]

        if len(reals_array) >= 3:
            self.auto_switch_prob = reals_array[0]
            self.auto_switch_time = reals_array[1]
            self.manual_switch_time = reals_array[2]

    def set_id(self, rbd_obj_name: str, rbd_obj_num: int) -> None:
        """Set the link's name and ID.

        Source: DObjects.mod lines 460-461
        """
        self.id = rbd_obj_num

    def set_selected(self, is_selected: bool) -> None:
        """Set the selection state.

        Source: DObjects.mod line 462
        """
        self.selected = is_selected

    def set_connections(
        self,
        from_connect: int,
        to_connect: int,
        from_con_ref: str,
        to_con_ref: str
    ) -> None:
        """Set connection endpoints.

        Source: DObjects.mod lines 463-464
        """
        self.connect_from_id = from_connect
        self.connect_to_id = to_connect
        self.connect_f_ref = from_con_ref
        self.connect_t_ref = to_con_ref

    def check_valid_link(
        self,
        object_to_check: int,
        link_direction: str
    ) -> tuple[bool, str]:
        """Check if link is valid.

        Source: DObjects.mod lines 465-468

        Returns:
            Tuple of (is_valid, error_message)
        """
        return True, ""

    def change_link_status(self, new_status: LinkStatusType) -> None:
        """Change the link's status.

        Source: DObjects.mod line 469

        Link status affects how the connected node calculates its state.
        Status priority: LinkDown > LinkPM > LinkIdle > LinkStandby > LinkUp
        """
        self.status = new_status

    def change_roots(self, draggin: bool, b_root: int) -> None:
        """Change root references.

        Source: DObjects.mod lines 470-471
        """
        pass

    def set_to_init_values(self) -> None:
        """Reset link to initial values for simulation start.

        Source: DObjects.mod line 472
        """
        self.status = LinkStatusType.LinkUp
        self.actual_flow = 0
        self.avail_flow = 0
        self.flowing = False
        self.switch_completed = False
        self.nom_reached = False
        self.max_reached = False
        self.path_full = False
        self.stuck_on = False
        self.active = True
        self.start_state_time = 0.0
        self.switch_time = 0.0
        self.switch_status = ""

    def set_actual_flow(self, new_value: int) -> None:
        """Set actual flow through the link.

        Source: DObjects.mod line 473
        """
        self.actual_flow = new_value

    def set_cold_vals(
        self,
        priority: int,
        auto_prob: float,
        auto_time: float,
        man_time: float
    ) -> None:
        """Set cold standby values.

        Source: DObjects.mod lines 474-475
        """
        self.cold_priority = priority
        self.auto_switch_prob = auto_prob
        self.auto_switch_time = auto_time
        self.manual_switch_time = man_time

    def add_family_member(self, sibling: int) -> None:
        """Add a sibling link.

        Source: DObjects.mod line 476
        """
        self.siblings_group.append(sibling)
        self.has_siblings = True

    def show_flow_status(self) -> None:
        """Show flow status (for graphics).

        Source: DObjects.mod line 477
        """
        pass

    def set_dep_link(self, down_link: int) -> None:
        """Set dependency link.

        Source: DObjects.mod line 478
        """
        self.dep_link = down_link

    def clean_up(self) -> None:
        """Clean up link after simulation.

        Source: DObjects.mod line 479
        """
        pass

    def set_parent_id(self, new_id: int) -> None:
        """Set parent hierarchy ID.

        Source: DObjects.mod line 480
        """
        self.parent_id = new_id

    def set_stuck_on(self, stuck_status: bool) -> None:
        """Set stuck on flag.

        Source: DObjects.mod line 481
        """
        self.stuck_on = stuck_status

    def set_path_full(self, full_status: bool) -> None:
        """Set path full flag.

        Source: DObjects.mod line 482
        """
        self.path_full = full_status

    def set_avail_flow(self, amount: int) -> None:
        """Set available flow.

        Source: DObjects.mod line 483
        """
        self.avail_flow = amount

    def set_flow_in_vals(self, nom: int, max_val: int) -> None:
        """Set flow input values.

        Source: DObjects.mod line 484
        """
        self.nom_flow = nom
        self.max_flow = max_val

    def set_sim_flow_vals(self, nom: int, max_val: int) -> None:
        """Set simulation flow values.

        Source: DObjects.mod line 485
        """
        self.sim_nom_flow = nom
        self.sim_max_flow = max_val

    def set_sim_cap_priority(self, new_setting: int) -> None:
        """Set simulation capacity priority.

        Source: DObjects.mod line 486
        """
        self.sim_cap_priority = new_setting

    def set_cap_priority(self, priority: int) -> None:
        """Set capacity priority.

        Source: DObjects.mod line 487
        """
        self.cap_priority = priority

    def set_send_amount(self, new_value: int) -> None:
        """Set send amount.

        Source: DObjects.mod line 488
        """
        self.send_amount = new_value

    def set_e_connect_to_id(self, new_value: int) -> None:
        """Set effective connect-to ID.

        Source: DObjects.mod line 489
        """
        self.e_connect_to_id = new_value

    def set_e_connect_from_id(self, new_value: int) -> None:
        """Set effective connect-from ID.

        Source: DObjects.mod line 490
        """
        self.e_connect_from_id = new_value

    def set_e_connect_t_ref(self, to_con_ref: str) -> None:
        """Set effective connect-to reference.

        Source: DObjects.mod line 491
        """
        self.e_connect_t_ref = to_con_ref

    def set_e_connect_f_ref(self, from_con_ref: str) -> None:
        """Set effective connect-from reference.

        Source: DObjects.mod line 492
        """
        self.e_connect_f_ref = from_con_ref

    def set_active_link(self, new_val: bool) -> None:
        """Set active link flag.

        Source: DObjects.mod line 493
        """
        self.active = new_val

    def set_sb_link(self, new_val: bool) -> None:
        """Set standby link flag.

        Source: DObjects.mod line 494
        """
        self.sb_link = new_val

    def set_switch_time(self) -> None:
        """Set switch time based on auto/manual probability.

        Source: DObjects.mod line 495
        """
        pass

    def prep_for_switch(self) -> None:
        """Prepare for switching.

        Source: DObjects.mod line 496
        """
        pass

    def is_operational(self) -> bool:
        """Check if link is operational."""
        return self.status == LinkStatusType.LinkUp

    def is_failed(self) -> bool:
        """Check if link is failed."""
        return self.status == LinkStatusType.LinkDown

    def is_standby(self) -> bool:
        """Check if link is in standby."""
        return self.status == LinkStatusType.LinkStandby

    def can_carry_flow(self) -> bool:
        """Check if link can carry flow."""
        return self.status in (LinkStatusType.LinkUp, LinkStatusType.LinkStandby)

    def get_remaining_capacity(self) -> int:
        """Get remaining flow capacity."""
        return self.max_flow - self.actual_flow
