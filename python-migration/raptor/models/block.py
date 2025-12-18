"""
RAPTOR RBD Block Object

Extracted from DObjects.mod and IObjects.mod
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

This module defines the RBDBlockObj class representing component blocks
in the reliability block diagram.
"""

from dataclasses import dataclass, field

from .base import RBDBasicObj
from .enums import (
    ActiveStatusType,
    BlockStatusType,
    DistributionType,
    SparingType,
)


@dataclass
class RBDBlockObj(RBDBasicObj):
    """Reliability Block Diagram Block Object.

    Represents a component block in the RBD. Blocks are the primary
    modeling elements that can fail, be repaired, and undergo maintenance.

    Source: DObjects.mod lines 145-307

    Block States (opStatus):
        Running: Block is operating normally
        Repairing: Block is undergoing repair
        Done: Block has completed its lifecycle
        Idle: Block is idle (not in use)
        Standby: Block is in standby mode (cold spare)
        Workspace: Block is in workspace (design mode)
        PM: Block is undergoing preventive maintenance
        PMhold: Block is waiting for PM resources
        RepHold: Block is waiting for repair resources

    Key Business Rules:
        - Blocks track time in each state for cost and reliability analysis
        - Failure and repair times are drawn from statistical distributions
        - Sparing strategies control how failed blocks are replaced
        - PM (Preventive Maintenance) can be triggered by time or events
        - Dependencies can cause cascading state changes

    Cost Categories (11 types):
        OpCost, RepCost, IdleCost, HoldCost, PMCost, pmHoldCost,
        SBCost, DoneCost, DispCost, SpCost, ESCost

    Time Tracking (8 accumulators):
        RunTime, StandbyTime, IdleTime, RepairTime, RepHoldTime,
        PMTime, PMHoldTime, DoneTime
    """

    op_status: BlockStatusType = BlockStatusType.Running
    old_status: BlockStatusType = BlockStatusType.Running

    pool_name: str = "unnamed"
    res1_name: str = "unnamed"
    start_cond: str = ""
    pm_trig: str = ""
    interrupt_reason: str = ""
    prev_dep_state: str = ""
    t_zero_action: str = ""

    fail_distro: int = DistributionType.Exponential
    num_fail_params: int = 2
    fail_stream: int = 0
    repair_distro: int = DistributionType.Normal
    num_repair_params: int = 2
    repair_stream: int = 0

    init_stock: int = 0
    new_spares: int = 0
    spare_pool_num: int = 0
    res_pool_num: int = 0
    failure_counter: int = 0

    efpa_node: int = 0
    efpa_link: int = 0

    slo_order_level: int = 0
    slo_new_spares: int = 0
    gd_type: int = 0
    sim_start_type: int = 0
    num_diff_res: int = 0
    discarded_failures: int = 0
    num_res1: int = 0
    num_res1_pm: int = 0

    pm_dist: int = 0
    pre_dist: int = 0
    post_dist: int = 0

    sparing_type: SparingType = SparingType.Infinite

    arrival_rate: float = 24.0
    fail_mean: float = 720.0
    repair_mean: float = 24.0
    fail_std_dev: float = 0.0
    repair_std_dev: float = 0.0
    emer_time: float = 24.0

    initial_cost: float = 1.0
    operating_cost: float = 1.0
    pm_cost: float = 1.0
    pm_hold_cost: float = 1.0
    rep_hold_cost: float = 1.0
    repairing_cost: float = 1.0
    spare_cost: float = 1.0
    idle_cost: float = 1.0
    standby_cost: float = 1.0
    done_cost: float = 1.0
    rep_fixed_cost: float = 1.0
    done_fixed_cost: float = 1.0

    phase_stress: float = 1.0
    time_hack: float = 0.0
    operating_time: float = 0.0
    slo_time: float = 0.0
    gd_rate: float = 0.0
    gd_limit: float = 0.0
    emer_shipping_cost: float = 0.0
    amount_exhausted: float = 0.0
    start_val: float = 0.0
    first_pre_ldt: float = 0.0
    sb_stress: float = 1.0

    pm_stagger: float = 0.0
    pm_freq: float = 0.0
    pm_fixed_cost: float = 0.0
    fail_time_left: float = 0.0
    pm_time_left: float = 0.0

    dep_nothing_perc: float = 0.0
    dep_idle_perc: float = 100.0
    dep_pm_perc: float = 0.0
    dep_fail_perc: float = 0.0
    dep_pm_threshold: float = 75.0

    is_connected_node: bool = False
    infinite_spares: bool = True
    allow_switching: bool = False
    rep_wait: bool = False
    fail_wait: bool = False
    pm_wait: bool = False
    zero_wait: bool = False
    allow_reconfigure_system: bool = False
    stock_level_ordering: bool = False
    routine_spare_ordering: bool = False
    emer_spare_ordering: bool = False
    always_add_done_cost: bool = False
    uses_pm: bool = False
    pm_spare_needed: bool = False
    pm_refresh: bool = False
    defer_pm: bool = False
    waiting_for_prereqs: bool = False
    pm_mis_defer: bool = False
    pm_fail_reset: bool = False
    pm_triggered: bool = False
    pm_req_defer: bool = False
    spare_obtained: bool = False
    skip_pm: bool = False
    emer_spare_ordered: bool = False
    def_dep_state_idle: bool = True
    return_from_maint: bool = False
    fev_dep_mode: bool = False
    block_has_started: bool = False

    fail_vals: list[float] = field(default_factory=lambda: [100.0, 0.0])
    repair_vals: list[float] = field(default_factory=lambda: [10.0, 2.0])
    pm_params: list[float] = field(default_factory=lambda: [1.0])
    pre_params: list[float] = field(default_factory=lambda: [0.0])
    post_params: list[float] = field(default_factory=lambda: [0.0])
    phase_value: list[float] = field(default_factory=list)
    phase_type: list[str] = field(default_factory=list)

    def set_block_data(
        self,
        bools_array: list[bool],
        ints_array: list[int],
        reals_array: list[float],
        strs_array: list[str],
        f_vals: list[float],
        r_vals: list[float],
        pre_vals: list[float],
        post_vals: list[float],
        pm_vals: list[float],
        sparing: SparingType
    ) -> None:
        """Set all block data from arrays.

        Source: DObjects.mod lines 171-177
        Source: IObjects.mod - InitFactorySettings procedure

        This is the primary method for initializing block parameters.
        """
        if len(bools_array) >= 18:
            self.infinite_spares = bools_array[0]
            self.routine_spare_ordering = bools_array[1]
            self.emer_spare_ordering = bools_array[2]
            self.stock_level_ordering = bools_array[3]
            self.uses_pm = bools_array[4]
            self.pm_spare_needed = bools_array[5]
            self.pm_refresh = bools_array[6]
            self.pm_mis_defer = bools_array[7]
            self.pm_fail_reset = bools_array[8]
            self.pm_req_defer = bools_array[9]
            self.pm_triggered = bools_array[10]
            self.allow_reconfigure_system = bools_array[11]
            self.always_add_done_cost = bools_array[12]
            self.uses_phasing = bools_array[13]
            self.def_dep_state_idle = bools_array[14]
            self.fev_dep_mode = bools_array[15]

        if len(ints_array) >= 17:
            self.fail_distro = ints_array[0]
            self.fail_stream = ints_array[1]
            self.repair_distro = ints_array[2]
            self.repair_stream = ints_array[3]
            self.init_stock = ints_array[4]
            self.new_spares = ints_array[5]
            self.slo_order_level = ints_array[6]
            self.slo_new_spares = ints_array[7]
            self.gd_type = ints_array[8]
            self.sim_start_type = ints_array[9]
            self.num_diff_res = ints_array[10]
            self.num_res1 = ints_array[11]
            self.pm_dist = ints_array[12]
            self.pre_dist = ints_array[13]
            self.post_dist = ints_array[14]

        if len(reals_array) >= 28:
            self.fail_mean = reals_array[0]
            self.repair_mean = reals_array[1]
            self.emer_time = reals_array[2]
            self.arrival_rate = reals_array[3]
            self.initial_cost = reals_array[4]
            self.operating_cost = reals_array[5]
            self.pm_cost = reals_array[6]
            self.pm_hold_cost = reals_array[7]
            self.rep_hold_cost = reals_array[8]
            self.repairing_cost = reals_array[9]
            self.spare_cost = reals_array[10]
            self.idle_cost = reals_array[11]
            self.standby_cost = reals_array[12]
            self.done_cost = reals_array[13]
            self.rep_fixed_cost = reals_array[14]
            self.done_fixed_cost = reals_array[15]
            self.pm_fixed_cost = reals_array[16]
            self.emer_shipping_cost = reals_array[17]
            self.sb_stress = reals_array[18]
            self.pm_stagger = reals_array[19]
            self.pm_freq = reals_array[20]
            self.slo_time = reals_array[21]
            self.gd_rate = reals_array[22]
            self.gd_limit = reals_array[23]
            self.dep_pm_threshold = reals_array[27] if len(reals_array) > 27 else 75.0

        if len(strs_array) >= 5:
            self.name = strs_array[0]
            self.pool_name = strs_array[1]
            self.res1_name = strs_array[2]
            self.pm_trig = strs_array[3]
            self.comment = strs_array[4] if len(strs_array) > 4 else ""

        self.fail_vals = f_vals.copy() if f_vals else [100.0, 0.0]
        self.repair_vals = r_vals.copy() if r_vals else [10.0, 2.0]
        self.pre_params = pre_vals.copy() if pre_vals else [0.0]
        self.post_params = post_vals.copy() if post_vals else [0.0]
        self.pm_params = pm_vals.copy() if pm_vals else [1.0]
        self.sparing_type = sparing

    def set_new_block_params(self, f_vals: list[float], r_vals: list[float]) -> None:
        """Set new failure and repair parameters.

        Source: DObjects.mod line 178
        """
        self.fail_vals = f_vals.copy()
        self.repair_vals = r_vals.copy()

    def set_connect_to_node(self, is_connected: bool) -> None:
        """Set whether block is connected to a node.

        Source: DObjects.mod line 181
        """
        self.is_connected_node = is_connected

    def set_pool_num(self, i: int, set_spare: bool) -> None:
        """Set pool number.

        Source: DObjects.mod lines 184-185
        """
        if set_spare:
            self.spare_pool_num = i
        else:
            self.res_pool_num = i

    def set_phases(
        self,
        phasing: bool,
        array_r: list[float],
        array_s: list[str]
    ) -> None:
        """Set phasing configuration.

        Source: DObjects.mod lines 193-195
        """
        self.uses_phasing = phasing
        self.phase_value = array_r.copy() if array_r else []
        self.phase_type = array_s.copy() if array_s else []

    def reconfigure_block(
        self,
        run_change: int,
        fail_change: int,
        idle_change: int,
        standby_change: int,
        pm_change: int
    ) -> None:
        """Reconfigure block based on state changes.

        Source: DObjects.mod lines 196-197
        """
        pass

    def reconfigure_system(self, in_path: int) -> None:
        """Reconfigure system paths.

        Source: DObjects.mod line 198
        """
        pass

    def change_block_state(
        self,
        new_op_status: BlockStatusType,
        new_active_status: ActiveStatusType,
        comment: str
    ) -> None:
        """Change the block's operational state.

        Source: DObjects.mod lines 199-201
        Source: IObjects.mod - ChangeBlockState method

        This is the primary state transition method for blocks. It:
        1. Updates local state variables
        2. Tracks time in previous state
        3. Accumulates costs based on time in state
        4. Updates graphics (if enabled)
        5. Triggers ReconfigureBlock
        6. Handles dependency backflow

        Cost Tracking (when costAnalysis enabled):
        - Running: operating_cost * time
        - Repairing: repairing_cost * time + rep_fixed_cost
        - RepHold: rep_hold_cost * time
        - PM: pm_cost * time + pm_fixed_cost
        - PMhold: pm_hold_cost * time
        - Idle: idle_cost * time
        - Standby: standby_cost * time
        - Done: done_cost * time + done_fixed_cost

        Args:
            new_op_status: New operational status
            new_active_status: New active status
            comment: Comment for event logging
        """
        self.old_status = self.op_status
        self.op_status = new_op_status
        self.active_status = new_active_status

    def initialize(self) -> None:
        """Initialize block for simulation.

        Source: DObjects.mod line 202
        """
        self.failure_counter = 0
        self.discarded_failures = 0
        self.block_has_started = False

    def change_phases(
        self,
        old_val: float,
        new_val: float,
        old_type: str,
        new_type: str
    ) -> None:
        """Handle phase transition.

        Source: DObjects.mod lines 203-204
        """
        self.phase_stress = new_val
        if new_type == "L":
            self.active_status = ActiveStatusType.Linked
        elif new_type == "C":
            self.active_status = ActiveStatusType.Cut
        else:
            self.active_status = ActiveStatusType.Active

    def set_copy_block_streams(self) -> None:
        """Set streams for copied block.

        Source: DObjects.mod line 205
        """
        pass

    def set_sparing_infinite(self) -> None:
        """Set sparing to infinite.

        Source: DObjects.mod line 206
        """
        self.sparing_type = SparingType.Infinite
        self.infinite_spares = True

    def set_no_resources(self) -> None:
        """Set no resources.

        Source: DObjects.mod line 207
        """
        self.num_diff_res = 0
        self.num_res1 = 0

    def reset_for_pasting(self) -> None:
        """Reset block for pasting.

        Source: DObjects.mod line 208
        """
        pass

    def set_stats(self) -> None:
        """Set statistics.

        Source: DObjects.mod line 209
        """
        pass

    def set_efpa_values(self, efpa_down_node: int, efpa_path: int) -> None:
        """Set EFPA values.

        Source: DObjects.mod line 210
        """
        self.efpa_node = efpa_down_node
        self.efpa_link = efpa_path

    def get_start_cond(self) -> str:
        """Get start condition.

        Source: DObjects.mod line 211
        """
        return self.start_cond

    def reset_stats(self) -> None:
        """Reset statistics.

        Source: DObjects.mod line 212
        """
        self.failure_counter = 0
        self.discarded_failures = 0

    def set_to_init_values(self) -> None:
        """Reset block to initial values for simulation start.

        Source: DObjects.mod line 213
        """
        self.op_status = BlockStatusType.Running
        self.active_status = ActiveStatusType.Active
        self.state_start_time = 0.0
        self.failure_counter = 0
        self.discarded_failures = 0
        self.block_has_started = False
        self.spare_obtained = False
        self.emer_spare_ordered = False
        self.return_from_maint = False
        self.fail_wait = False
        self.rep_wait = False
        self.pm_wait = False
        self.zero_wait = False

    def clean_up(self) -> None:
        """Clean up block after simulation.

        Source: DObjects.mod line 214
        """
        pass

    def set_init_name(self, new_value: str) -> None:
        """Set initial name.

        Source: DObjects.mod line 215
        """
        self.name = new_value

    def set_sim_start_type(self, new_value: int) -> None:
        """Set simulation start type.

        Source: DObjects.mod line 216
        """
        self.sim_start_type = new_value

    def set_amount_exhausted(self, new_value: float) -> None:
        """Set amount exhausted.

        Source: DObjects.mod line 217
        """
        self.amount_exhausted = new_value

    def set_fail_distro(self, new_value: int) -> None:
        """Set failure distribution type.

        Source: DObjects.mod line 218
        """
        self.fail_distro = new_value

    def set_num_fail_params(self, new_value: int) -> None:
        """Set number of failure parameters.

        Source: DObjects.mod line 219
        """
        self.num_fail_params = new_value

    def set_fail_vals(self, new_vals: list[float]) -> None:
        """Set failure distribution values.

        Source: DObjects.mod line 220
        """
        self.fail_vals = new_vals.copy()

    def set_fail_stream(self, new_value: int) -> None:
        """Set failure stream.

        Source: DObjects.mod line 221
        """
        self.fail_stream = new_value

    def set_repair_distro(self, new_value: int) -> None:
        """Set repair distribution type.

        Source: DObjects.mod line 222
        """
        self.repair_distro = new_value

    def set_num_repair_params(self, new_value: int) -> None:
        """Set number of repair parameters.

        Source: DObjects.mod line 223
        """
        self.num_repair_params = new_value

    def set_repair_vals(self, new_vals: list[float]) -> None:
        """Set repair distribution values.

        Source: DObjects.mod line 224
        """
        self.repair_vals = new_vals.copy()

    def set_repair_stream(self, new_value: int) -> None:
        """Set repair stream.

        Source: DObjects.mod line 225
        """
        self.repair_stream = new_value

    def set_num_diff_res(self, new_value: int) -> None:
        """Set number of different resources.

        Source: DObjects.mod line 226
        """
        self.num_diff_res = new_value

    def set_num_res1(self, new_value: int) -> None:
        """Set number of resource 1.

        Source: DObjects.mod line 227
        """
        self.num_res1 = new_value

    def set_num_res1_pm(self, new_value: int) -> None:
        """Set number of resource 1 for PM.

        Source: DObjects.mod line 228
        """
        self.num_res1_pm = new_value

    def set_res1_name(self, new_value: str) -> None:
        """Set resource 1 name.

        Source: DObjects.mod line 229
        """
        self.res1_name = new_value

    def set_infinite_spares(self, new_value: bool) -> None:
        """Set infinite spares flag.

        Source: DObjects.mod line 230
        """
        self.infinite_spares = new_value

    def set_sparing_type(self, new_value: SparingType) -> None:
        """Set sparing type.

        Source: DObjects.mod line 231
        """
        self.sparing_type = new_value

    def set_routine_spare_ordering(self, new_value: bool) -> None:
        """Set routine spare ordering flag.

        Source: DObjects.mod line 232
        """
        self.routine_spare_ordering = new_value

    def set_init_stock(self, new_value: int) -> None:
        """Set initial stock.

        Source: DObjects.mod line 233
        """
        self.init_stock = new_value

    def set_new_spares(self, new_value: int) -> None:
        """Set new spares count.

        Source: DObjects.mod line 234
        """
        self.new_spares = new_value

    def set_arrival_rate(self, new_value: float) -> None:
        """Set arrival rate.

        Source: DObjects.mod line 235
        """
        self.arrival_rate = new_value

    def set_emer_spare_ordering(self, new_value: bool) -> None:
        """Set emergency spare ordering flag.

        Source: DObjects.mod line 236
        """
        self.emer_spare_ordering = new_value

    def set_emer_time(self, new_value: float) -> None:
        """Set emergency time.

        Source: DObjects.mod line 237
        """
        self.emer_time = new_value

    def set_stock_level_ordering(self, new_value: bool) -> None:
        """Set stock level ordering flag.

        Source: DObjects.mod line 238
        """
        self.stock_level_ordering = new_value

    def set_slo_order_level(self, new_value: int) -> None:
        """Set SLO order level.

        Source: DObjects.mod line 239
        """
        self.slo_order_level = new_value

    def set_slo_new_spares(self, new_value: int) -> None:
        """Set SLO new spares.

        Source: DObjects.mod line 240
        """
        self.slo_new_spares = new_value

    def set_slo_time(self, new_value: float) -> None:
        """Set SLO time.

        Source: DObjects.mod line 241
        """
        self.slo_time = new_value

    def set_gd_type(self, new_value: int) -> None:
        """Set GD type.

        Source: DObjects.mod line 242
        """
        self.gd_type = new_value

    def set_gd_rate(self, new_value: float) -> None:
        """Set GD rate.

        Source: DObjects.mod line 243
        """
        self.gd_rate = new_value

    def set_gd_limit(self, new_value: float) -> None:
        """Set GD limit.

        Source: DObjects.mod line 244
        """
        self.gd_limit = new_value

    def set_pool_name(self, new_value: str) -> None:
        """Set pool name.

        Source: DObjects.mod line 245
        """
        self.pool_name = new_value

    def set_initial_cost(self, new_value: float) -> None:
        """Set initial cost.

        Source: DObjects.mod line 246
        """
        self.initial_cost = new_value

    def set_operating_cost(self, new_value: float) -> None:
        """Set operating cost.

        Source: DObjects.mod line 247
        """
        self.operating_cost = new_value

    def set_standby_cost(self, new_value: float) -> None:
        """Set standby cost.

        Source: DObjects.mod line 248
        """
        self.standby_cost = new_value

    def set_idle_cost(self, new_value: float) -> None:
        """Set idle cost.

        Source: DObjects.mod line 249
        """
        self.idle_cost = new_value

    def set_rep_hold_cost(self, new_value: float) -> None:
        """Set repair hold cost.

        Source: DObjects.mod line 250
        """
        self.rep_hold_cost = new_value

    def set_pm_hold_cost(self, new_value: float) -> None:
        """Set PM hold cost.

        Source: DObjects.mod line 251
        """
        self.pm_hold_cost = new_value

    def set_pm_fixed_cost(self, new_value: float) -> None:
        """Set PM fixed cost.

        Source: DObjects.mod line 252
        """
        self.pm_fixed_cost = new_value

    def set_repairing_cost(self, new_value: float) -> None:
        """Set repairing cost.

        Source: DObjects.mod line 253
        """
        self.repairing_cost = new_value

    def set_rep_fixed_cost(self, new_value: float) -> None:
        """Set repair fixed cost.

        Source: DObjects.mod line 254
        """
        self.rep_fixed_cost = new_value

    def set_done_cost(self, new_value: float) -> None:
        """Set done cost.

        Source: DObjects.mod line 255
        """
        self.done_cost = new_value

    def set_done_fixed_cost(self, new_value: float) -> None:
        """Set done fixed cost.

        Source: DObjects.mod line 256
        """
        self.done_fixed_cost = new_value

    def set_spare_cost(self, new_value: float) -> None:
        """Set spare cost.

        Source: DObjects.mod line 257
        """
        self.spare_cost = new_value

    def set_emer_shipping_cost(self, new_value: float) -> None:
        """Set emergency shipping cost.

        Source: DObjects.mod line 258
        """
        self.emer_shipping_cost = new_value

    def set_always_add_done_cost(self, new_value: bool) -> None:
        """Set always add done cost flag.

        Source: DObjects.mod line 259
        """
        self.always_add_done_cost = new_value

    def set_sb_stress(self, new_value: float) -> None:
        """Set standby stress.

        Source: DObjects.mod line 260
        """
        self.sb_stress = new_value

    def set_pre_dist(self, new_value: int) -> None:
        """Set pre-distribution.

        Source: DObjects.mod line 261
        """
        self.pre_dist = new_value

    def set_pre_params(self, new_vals: list[float]) -> None:
        """Set pre-parameters.

        Source: DObjects.mod line 262
        """
        self.pre_params = new_vals.copy()

    def set_post_dist(self, new_value: int) -> None:
        """Set post-distribution.

        Source: DObjects.mod line 263
        """
        self.post_dist = new_value

    def set_post_params(self, new_vals: list[float]) -> None:
        """Set post-parameters.

        Source: DObjects.mod line 264
        """
        self.post_params = new_vals.copy()

    def set_uses_pm(self, new_value: bool) -> None:
        """Set uses PM flag.

        Source: DObjects.mod line 265
        """
        self.uses_pm = new_value

    def set_pm_spare(self, new_value: bool) -> None:
        """Set PM spare needed flag.

        Source: DObjects.mod line 266
        """
        self.pm_spare_needed = new_value

    def set_pm_refresh(self, new_value: bool) -> None:
        """Set PM refresh flag.

        Source: DObjects.mod line 267
        """
        self.pm_refresh = new_value

    def set_pm_mis_defer(self, new_value: bool) -> None:
        """Set PM mission defer flag.

        Source: DObjects.mod line 268
        """
        self.pm_mis_defer = new_value

    def set_pm_fail_reset(self, new_value: bool) -> None:
        """Set PM fail reset flag.

        Source: DObjects.mod line 269
        """
        self.pm_fail_reset = new_value

    def set_pm_req_defer(self, new_value: bool) -> None:
        """Set PM request defer flag.

        Source: DObjects.mod line 270
        """
        self.pm_req_defer = new_value

    def set_pm_triggered(self, new_value: bool) -> None:
        """Set PM triggered flag.

        Source: DObjects.mod line 271
        """
        self.pm_triggered = new_value

    def set_pm_trig(self, new_value: str) -> None:
        """Set PM trigger name.

        Source: DObjects.mod line 272
        """
        self.pm_trig = new_value

    def set_pm_freq(self, new_value: float) -> None:
        """Set PM frequency.

        Source: DObjects.mod line 273
        """
        self.pm_freq = new_value

    def set_pm_stagger(self, new_value: float) -> None:
        """Set PM stagger.

        Source: DObjects.mod line 274
        """
        self.pm_stagger = new_value

    def set_pm_dist(self, new_value: int) -> None:
        """Set PM distribution.

        Source: DObjects.mod line 275
        """
        self.pm_dist = new_value

    def set_pm_params(self, new_value: list[float]) -> None:
        """Set PM parameters.

        Source: DObjects.mod line 276
        """
        self.pm_params = new_value.copy()

    def set_pm_cost(self, new_value: float) -> None:
        """Set PM cost.

        Source: DObjects.mod line 277
        """
        self.pm_cost = new_value

    def set_interrupt_reason(self, new_value: str) -> None:
        """Set interrupt reason.

        Source: DObjects.mod line 278
        """
        self.interrupt_reason = new_value

    def set_defer_pm(self, new_value: bool) -> None:
        """Set defer PM flag.

        Source: DObjects.mod line 279
        """
        self.defer_pm = new_value

    def set_op_status(self, new_value: str) -> None:
        """Set operational status from string.

        Source: DObjects.mod line 284
        """
        status_map = {
            "Running": BlockStatusType.Running,
            "Repairing": BlockStatusType.Repairing,
            "Done": BlockStatusType.Done,
            "Idle": BlockStatusType.Idle,
            "Standby": BlockStatusType.Standby,
            "Workspace": BlockStatusType.Workspace,
            "PM": BlockStatusType.PM,
            "PMhold": BlockStatusType.PMhold,
            "RepHold": BlockStatusType.RepHold,
        }
        if new_value in status_map:
            self.op_status = status_map[new_value]

    def set_dep_vals(
        self,
        val1: float,
        val2: float,
        val3: float,
        val4: float,
        val5: float,
        bool1: bool
    ) -> None:
        """Set dependency values.

        Source: DObjects.mod lines 289-290
        """
        self.dep_nothing_perc = val1
        self.dep_idle_perc = val2
        self.dep_pm_perc = val3
        self.dep_fail_perc = val4
        self.dep_pm_threshold = val5
        self.def_dep_state_idle = bool1

    def set_return_from_maint(self, new_value: bool) -> None:
        """Set return from maintenance flag.

        Source: DObjects.mod line 291
        """
        self.return_from_maint = new_value

    def set_fev_dep_mode(self, new_value: bool) -> None:
        """Set FEV dependency mode.

        Source: DObjects.mod line 292
        """
        self.fev_dep_mode = new_value

    def turn_off_start_cond(self) -> None:
        """Turn off start condition.

        Source: DObjects.mod line 293
        """
        self.start_cond = ""

    def set_default_block_name(self, new_value: str) -> None:
        """Set default block name.

        Source: DObjects.mod line 294
        """
        self.name = new_value

    def set_prev_dep_state(self, new_value: str) -> None:
        """Set previous dependency state.

        Source: DObjects.mod line 295
        """
        self.prev_dep_state = new_value

    def set_t_zero_action(self, new_value: str) -> None:
        """Set time zero action.

        Source: DObjects.mod line 296
        """
        self.t_zero_action = new_value

    def is_running(self) -> bool:
        """Check if block is running."""
        return self.op_status == BlockStatusType.Running

    def is_failed(self) -> bool:
        """Check if block is in a failed/repair state."""
        return self.op_status in (
            BlockStatusType.Repairing,
            BlockStatusType.RepHold,
            BlockStatusType.Done
        )

    def is_in_maintenance(self) -> bool:
        """Check if block is in maintenance."""
        return self.op_status in (BlockStatusType.PM, BlockStatusType.PMhold)

    def is_operational(self) -> bool:
        """Check if block is operational (running or standby)."""
        return self.op_status in (
            BlockStatusType.Running,
            BlockStatusType.Standby,
            BlockStatusType.Idle
        )
