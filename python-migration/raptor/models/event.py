"""
RAPTOR RBD Event Object

Extracted from DObjects.mod and IObjects.mod
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

This module defines the RBDEventObj class representing events in the
reliability block diagram.
"""

from dataclasses import dataclass, field

from .base import RBDBasicObj
from .enums import ActiveStatusType, DistributionType, EventStatusType


@dataclass
class RBDEventObj(RBDBasicObj):
    """Reliability Block Diagram Event Object.

    Represents an event in the RBD. Events are discrete occurrences that
    can trigger state changes in the system.

    Source: DObjects.mod lines 309-367

    Event States (opStatus):
        Armed: Event is armed and ready to trigger
        Success: Event has triggered successfully
        Failure: Event has failed

    Key Business Rules:
        - Events have failure distributions like blocks
        - Events can trigger state changes in dependent components
        - Events participate in dependency networks
        - Events track costs (initial, operating, repairing)
    """

    op_status: EventStatusType = EventStatusType.Armed
    old_status: EventStatusType = EventStatusType.Armed

    fail_distro: int = DistributionType.Exponential
    fail_stream: int = 0
    failure_counter: int = 0
    discarded_failures: int = 0

    efpa_node: int = 0
    efpa_link: int = 0

    fail_mean: float = 100.0
    fail_std_dev: float = 0.0
    initial_cost: float = 1.0
    operating_cost: float = 1.0
    repairing_cost: float = 1.0

    is_connected_node: bool = False
    allow_reconfigure_system: bool = False

    fail_vals: list[float] = field(default_factory=lambda: [100.0])
    phase_value: list[float] = field(default_factory=list)
    phase_type: list[str] = field(default_factory=list)

    def set_init_name(self, new_value: str) -> None:
        """Set initial name.

        Source: DObjects.mod line 317
        """
        self.name = new_value

    def set_event_data(
        self,
        uses_phase: bool,
        f_dist: int,
        f_strm: int,
        op_cost: float,
        rep_cost: float,
        init_cost: float,
        f_val: float,
        e_name: str,
        comm: str
    ) -> None:
        """Set all event data.

        Source: DObjects.mod lines 318-321
        """
        self.uses_phasing = uses_phase
        self.fail_distro = f_dist
        self.fail_stream = f_strm
        self.operating_cost = op_cost
        self.repairing_cost = rep_cost
        self.initial_cost = init_cost
        self.fail_vals = [f_val]
        self.name = e_name
        self.comment = comm

    def set_new_event_params(self, f_val: float) -> None:
        """Set new event parameters.

        Source: DObjects.mod line 322
        """
        self.fail_vals = [f_val]

    def set_connect_to_node(self, is_connected: bool) -> None:
        """Set whether event is connected to a node.

        Source: DObjects.mod line 325
        """
        self.is_connected_node = is_connected

    def copy_rest_of_data(
        self,
        into_num: int,
        out_of_num: int,
        x_pos: float,
        y_pos: float
    ) -> None:
        """Copy remaining data.

        Source: DObjects.mod lines 326-327
        """
        self.connect_into_num = into_num
        self.connect_out_of_num = out_of_num
        self.x_position = x_pos
        self.y_position = y_pos

    def mass_edit_event(
        self,
        change_sp: bool,
        change_p: bool,
        use_p: bool,
        change_rs: bool,
        change_name: bool,
        new_rs: int,
        new_sp: float,
        name_change_type: str,
        new_name: str
    ) -> bool:
        """Mass edit event properties.

        Source: DObjects.mod lines 328-333

        Returns:
            True if name was truncated due to length
        """
        name_msg = False

        if change_p:
            self.uses_phasing = use_p

        if change_rs:
            self.fail_stream = new_rs

        if change_sp:
            self.fail_vals = [new_sp]

        if change_name:
            if name_change_type == "prefix":
                temp_name = new_name + self.name
            elif name_change_type == "suffix":
                temp_name = self.name + new_name
            elif name_change_type == "replace":
                temp_name = new_name
            else:
                temp_name = self.name

            if len(temp_name) > 20:
                name_msg = True
            else:
                self.name = temp_name

        return name_msg

    def set_phases(
        self,
        phasing: bool,
        array_r: list[float],
        array_s: list[str]
    ) -> None:
        """Set phasing configuration.

        Source: DObjects.mod lines 334-336
        """
        self.uses_phasing = phasing
        self.phase_value = array_r.copy() if array_r else []
        self.phase_type = array_s.copy() if array_s else []

    def reconfigure_event(self, run_change: int, fail_change: int) -> None:
        """Reconfigure event based on state changes.

        Source: DObjects.mod line 337
        """
        pass

    def reconfigure_system(self, in_path: int) -> None:
        """Reconfigure system paths.

        Source: DObjects.mod line 338
        """
        pass

    def change_event_state(
        self,
        new_op_status: EventStatusType,
        new_active_status: ActiveStatusType,
        comment: str
    ) -> None:
        """Change the event's operational state.

        Source: DObjects.mod lines 339-341

        Args:
            new_op_status: New operational status
            new_active_status: New active status
            comment: Comment for event logging
        """
        self.old_status = self.op_status
        self.op_status = new_op_status
        self.active_status = new_active_status

    def initialize(self) -> None:
        """Initialize event for simulation.

        Source: DObjects.mod line 342
        """
        self.failure_counter = 0
        self.discarded_failures = 0

    def change_phases(
        self,
        old_val: float,
        new_val: float,
        old_type: str,
        new_type: str
    ) -> None:
        """Handle phase transition.

        Source: DObjects.mod lines 343-344
        """
        if new_type == "L":
            self.active_status = ActiveStatusType.Linked
        elif new_type == "C":
            self.active_status = ActiveStatusType.Cut
        else:
            self.active_status = ActiveStatusType.Active

    def set_event_defs(self) -> None:
        """Set event defaults.

        Source: DObjects.mod line 345
        """
        pass

    def set_copy_event_stream(self) -> None:
        """Set stream for copied event.

        Source: DObjects.mod line 346
        """
        pass

    def reset_for_pasting(self) -> None:
        """Reset event for pasting.

        Source: DObjects.mod line 347
        """
        pass

    def set_efpa_values(self, efpa_down_node: int, efpa_path: int) -> None:
        """Set EFPA values.

        Source: DObjects.mod line 348
        """
        self.efpa_node = efpa_down_node
        self.efpa_link = efpa_path

    def conduct_event(self) -> None:
        """Conduct the event.

        Source: DObjects.mod line 349
        """
        pass

    def reset_stats(self) -> None:
        """Reset statistics.

        Source: DObjects.mod line 350
        """
        self.failure_counter = 0
        self.discarded_failures = 0

    def set_to_init_values(self) -> None:
        """Reset event to initial values for simulation start.

        Source: DObjects.mod line 351
        """
        self.op_status = EventStatusType.Armed
        self.active_status = ActiveStatusType.Active
        self.state_start_time = 0.0
        self.failure_counter = 0
        self.discarded_failures = 0

    def clean_up(self) -> None:
        """Clean up event after simulation.

        Source: DObjects.mod line 352
        """
        pass

    def set_fail_distro(self, new_value: int) -> None:
        """Set failure distribution type.

        Source: DObjects.mod line 353
        """
        self.fail_distro = new_value

    def set_fail_vals(self, new_val: float) -> None:
        """Set failure distribution value.

        Source: DObjects.mod line 354
        """
        self.fail_vals = [new_val]

    def set_fail_stream(self, new_value: int) -> None:
        """Set failure stream.

        Source: DObjects.mod line 355
        """
        self.fail_stream = new_value

    def set_initial_cost(self, new_value: float) -> None:
        """Set initial cost.

        Source: DObjects.mod line 356
        """
        self.initial_cost = new_value

    def set_operating_cost(self, new_value: float) -> None:
        """Set operating cost.

        Source: DObjects.mod line 357
        """
        self.operating_cost = new_value

    def set_repairing_cost(self, new_value: float) -> None:
        """Set repairing cost.

        Source: DObjects.mod line 358
        """
        self.repairing_cost = new_value

    def fev_initialize(self) -> None:
        """Initialize for FEV mode.

        Source: DObjects.mod line 359
        """
        pass

    def fev_start_cond(self) -> None:
        """Set FEV start condition.

        Source: DObjects.mod line 360
        """
        pass

    def fev_clean_up(self) -> None:
        """Clean up FEV mode.

        Source: DObjects.mod line 361
        """
        pass

    def fev_reset(self) -> None:
        """Reset FEV mode.

        Source: DObjects.mod line 362
        """
        pass

    def set_op_status(self, new_value: str) -> None:
        """Set operational status from string.

        Source: DObjects.mod line 363
        """
        status_map = {
            "Armed": EventStatusType.Armed,
            "Success": EventStatusType.Success,
            "Failure": EventStatusType.Failure,
        }
        if new_value in status_map:
            self.op_status = status_map[new_value]

    def show_anal_color(self) -> None:
        """Show analysis color.

        Source: DObjects.mod line 364
        """
        pass

    def is_armed(self) -> bool:
        """Check if event is armed."""
        return self.op_status == EventStatusType.Armed

    def is_success(self) -> bool:
        """Check if event succeeded."""
        return self.op_status == EventStatusType.Success

    def is_failure(self) -> bool:
        """Check if event failed."""
        return self.op_status == EventStatusType.Failure
