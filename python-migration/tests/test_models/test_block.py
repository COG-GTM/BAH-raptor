"""
Unit tests for RBDBlockObj.

Tests the block object implementation extracted from DObjects.mod and IObjects.mod.
"""


from raptor.models.block import RBDBlockObj
from raptor.models.enums import ActiveStatusType, BlockStatusType, SparingType


class TestRBDBlockObjCreation:
    """Tests for RBDBlockObj creation and initialization."""

    def test_default_creation(self) -> None:
        """Test creating a block with default values."""
        block = RBDBlockObj()
        assert block.id == 0
        assert block.name == "unnamed"
        assert block.op_status == BlockStatusType.Running
        assert block.active_status == ActiveStatusType.Active
        assert block.sparing_type == SparingType.Infinite

    def test_creation_with_values(self) -> None:
        """Test creating a block with custom values."""
        block = RBDBlockObj(
            id=1,
            name="TestBlock",
            fail_mean=500.0,
            repair_mean=10.0,
        )
        assert block.id == 1
        assert block.name == "TestBlock"
        assert block.fail_mean == 500.0
        assert block.repair_mean == 10.0


class TestRBDBlockObjStateTransitions:
    """Tests for RBDBlockObj state transitions."""

    def test_change_block_state(self) -> None:
        """Test changing block state."""
        block = RBDBlockObj()
        block.change_block_state(
            BlockStatusType.Repairing,
            ActiveStatusType.Active,
            "Test failure"
        )
        assert block.op_status == BlockStatusType.Repairing
        assert block.old_status == BlockStatusType.Running
        assert block.active_status == ActiveStatusType.Active

    def test_change_phases_to_linked(self) -> None:
        """Test phase change to Linked."""
        block = RBDBlockObj()
        block.change_phases(1.0, 0.5, "A", "L")
        assert block.phase_stress == 0.5
        assert block.active_status == ActiveStatusType.Linked

    def test_change_phases_to_cut(self) -> None:
        """Test phase change to Cut."""
        block = RBDBlockObj()
        block.change_phases(1.0, 0.5, "A", "C")
        assert block.active_status == ActiveStatusType.Cut

    def test_change_phases_to_active(self) -> None:
        """Test phase change to Active."""
        block = RBDBlockObj()
        block.change_phases(1.0, 0.5, "A", "A")
        assert block.active_status == ActiveStatusType.Active


class TestRBDBlockObjInitialization:
    """Tests for RBDBlockObj initialization methods."""

    def test_initialize(self) -> None:
        """Test block initialization."""
        block = RBDBlockObj()
        block.failure_counter = 10
        block.discarded_failures = 5
        block.block_has_started = True

        block.initialize()

        assert block.failure_counter == 0
        assert block.discarded_failures == 0
        assert block.block_has_started is False

    def test_set_to_init_values(self) -> None:
        """Test resetting to initial values."""
        block = RBDBlockObj()
        block.op_status = BlockStatusType.Done
        block.active_status = ActiveStatusType.Cut
        block.failure_counter = 10
        block.spare_obtained = True

        block.set_to_init_values()

        assert block.op_status == BlockStatusType.Running
        assert block.active_status == ActiveStatusType.Active
        assert block.failure_counter == 0
        assert block.spare_obtained is False


class TestRBDBlockObjDistributionSetters:
    """Tests for RBDBlockObj distribution setters."""

    def test_set_fail_distro(self) -> None:
        """Test setting failure distribution."""
        block = RBDBlockObj()
        block.set_fail_distro(7)
        assert block.fail_distro == 7

    def test_set_num_fail_params(self) -> None:
        """Test setting number of failure parameters."""
        block = RBDBlockObj()
        block.set_num_fail_params(3)
        assert block.num_fail_params == 3

    def test_set_fail_vals(self) -> None:
        """Test setting failure values."""
        block = RBDBlockObj()
        block.set_fail_vals([100.0, 10.0])
        assert block.fail_vals == [100.0, 10.0]

    def test_set_fail_stream(self) -> None:
        """Test setting failure stream."""
        block = RBDBlockObj()
        block.set_fail_stream(5)
        assert block.fail_stream == 5

    def test_set_repair_distro(self) -> None:
        """Test setting repair distribution."""
        block = RBDBlockObj()
        block.set_repair_distro(4)
        assert block.repair_distro == 4

    def test_set_num_repair_params(self) -> None:
        """Test setting number of repair parameters."""
        block = RBDBlockObj()
        block.set_num_repair_params(2)
        assert block.num_repair_params == 2

    def test_set_repair_vals(self) -> None:
        """Test setting repair values."""
        block = RBDBlockObj()
        block.set_repair_vals([24.0, 4.0])
        assert block.repair_vals == [24.0, 4.0]

    def test_set_repair_stream(self) -> None:
        """Test setting repair stream."""
        block = RBDBlockObj()
        block.set_repair_stream(3)
        assert block.repair_stream == 3


class TestRBDBlockObjSparingSetters:
    """Tests for RBDBlockObj sparing setters."""

    def test_set_sparing_infinite(self) -> None:
        """Test setting infinite sparing."""
        block = RBDBlockObj()
        block.sparing_type = SparingType.Custom
        block.infinite_spares = False

        block.set_sparing_infinite()

        assert block.sparing_type == SparingType.Infinite
        assert block.infinite_spares is True

    def test_set_sparing_type(self) -> None:
        """Test setting sparing type."""
        block = RBDBlockObj()
        block.set_sparing_type(SparingType.SparePool)
        assert block.sparing_type == SparingType.SparePool

    def test_set_infinite_spares(self) -> None:
        """Test setting infinite spares flag."""
        block = RBDBlockObj()
        block.set_infinite_spares(False)
        assert block.infinite_spares is False

    def test_set_init_stock(self) -> None:
        """Test setting initial stock."""
        block = RBDBlockObj()
        block.set_init_stock(10)
        assert block.init_stock == 10

    def test_set_new_spares(self) -> None:
        """Test setting new spares count."""
        block = RBDBlockObj()
        block.set_new_spares(5)
        assert block.new_spares == 5


class TestRBDBlockObjCostSetters:
    """Tests for RBDBlockObj cost setters."""

    def test_set_initial_cost(self) -> None:
        """Test setting initial cost."""
        block = RBDBlockObj()
        block.set_initial_cost(1000.0)
        assert block.initial_cost == 1000.0

    def test_set_operating_cost(self) -> None:
        """Test setting operating cost."""
        block = RBDBlockObj()
        block.set_operating_cost(50.0)
        assert block.operating_cost == 50.0

    def test_set_standby_cost(self) -> None:
        """Test setting standby cost."""
        block = RBDBlockObj()
        block.set_standby_cost(10.0)
        assert block.standby_cost == 10.0

    def test_set_idle_cost(self) -> None:
        """Test setting idle cost."""
        block = RBDBlockObj()
        block.set_idle_cost(5.0)
        assert block.idle_cost == 5.0

    def test_set_repairing_cost(self) -> None:
        """Test setting repairing cost."""
        block = RBDBlockObj()
        block.set_repairing_cost(100.0)
        assert block.repairing_cost == 100.0

    def test_set_pm_cost(self) -> None:
        """Test setting PM cost."""
        block = RBDBlockObj()
        block.set_pm_cost(75.0)
        assert block.pm_cost == 75.0

    def test_set_spare_cost(self) -> None:
        """Test setting spare cost."""
        block = RBDBlockObj()
        block.set_spare_cost(500.0)
        assert block.spare_cost == 500.0


class TestRBDBlockObjPMSetters:
    """Tests for RBDBlockObj PM (Preventive Maintenance) setters."""

    def test_set_uses_pm(self) -> None:
        """Test setting uses PM flag."""
        block = RBDBlockObj()
        block.set_uses_pm(True)
        assert block.uses_pm is True

    def test_set_pm_freq(self) -> None:
        """Test setting PM frequency."""
        block = RBDBlockObj()
        block.set_pm_freq(720.0)
        assert block.pm_freq == 720.0

    def test_set_pm_stagger(self) -> None:
        """Test setting PM stagger."""
        block = RBDBlockObj()
        block.set_pm_stagger(24.0)
        assert block.pm_stagger == 24.0

    def test_set_pm_dist(self) -> None:
        """Test setting PM distribution."""
        block = RBDBlockObj()
        block.set_pm_dist(4)
        assert block.pm_dist == 4

    def test_set_pm_params(self) -> None:
        """Test setting PM parameters."""
        block = RBDBlockObj()
        block.set_pm_params([8.0, 2.0])
        assert block.pm_params == [8.0, 2.0]

    def test_set_pm_spare(self) -> None:
        """Test setting PM spare needed flag."""
        block = RBDBlockObj()
        block.set_pm_spare(True)
        assert block.pm_spare_needed is True

    def test_set_pm_refresh(self) -> None:
        """Test setting PM refresh flag."""
        block = RBDBlockObj()
        block.set_pm_refresh(True)
        assert block.pm_refresh is True

    def test_set_pm_trig(self) -> None:
        """Test setting PM trigger."""
        block = RBDBlockObj()
        block.set_pm_trig("EventTrigger")
        assert block.pm_trig == "EventTrigger"


class TestRBDBlockObjDependencySetters:
    """Tests for RBDBlockObj dependency setters."""

    def test_set_dep_vals(self) -> None:
        """Test setting dependency values."""
        block = RBDBlockObj()
        block.set_dep_vals(10.0, 70.0, 10.0, 10.0, 80.0, True)
        assert block.dep_nothing_perc == 10.0
        assert block.dep_idle_perc == 70.0
        assert block.dep_pm_perc == 10.0
        assert block.dep_fail_perc == 10.0
        assert block.dep_pm_threshold == 80.0
        assert block.def_dep_state_idle is True


class TestRBDBlockObjHelpers:
    """Tests for RBDBlockObj helper methods."""

    def test_is_running(self) -> None:
        """Test running status check."""
        block = RBDBlockObj()
        block.op_status = BlockStatusType.Running
        assert block.is_running() is True

        block.op_status = BlockStatusType.Repairing
        assert block.is_running() is False

    def test_is_failed(self) -> None:
        """Test failed status check."""
        block = RBDBlockObj()
        block.op_status = BlockStatusType.Repairing
        assert block.is_failed() is True

        block.op_status = BlockStatusType.RepHold
        assert block.is_failed() is True

        block.op_status = BlockStatusType.Done
        assert block.is_failed() is True

        block.op_status = BlockStatusType.Running
        assert block.is_failed() is False

    def test_is_in_maintenance(self) -> None:
        """Test maintenance status check."""
        block = RBDBlockObj()
        block.op_status = BlockStatusType.PM
        assert block.is_in_maintenance() is True

        block.op_status = BlockStatusType.PMhold
        assert block.is_in_maintenance() is True

        block.op_status = BlockStatusType.Running
        assert block.is_in_maintenance() is False

    def test_is_operational(self) -> None:
        """Test operational status check."""
        block = RBDBlockObj()
        block.op_status = BlockStatusType.Running
        assert block.is_operational() is True

        block.op_status = BlockStatusType.Standby
        assert block.is_operational() is True

        block.op_status = BlockStatusType.Idle
        assert block.is_operational() is True

        block.op_status = BlockStatusType.Repairing
        assert block.is_operational() is False

    def test_set_op_status_from_string(self) -> None:
        """Test setting operational status from string."""
        block = RBDBlockObj()

        block.set_op_status("Running")
        assert block.op_status == BlockStatusType.Running

        block.set_op_status("Repairing")
        assert block.op_status == BlockStatusType.Repairing

        block.set_op_status("PM")
        assert block.op_status == BlockStatusType.PM

    def test_set_efpa_values(self) -> None:
        """Test setting EFPA values."""
        block = RBDBlockObj()
        block.set_efpa_values(5, 10)
        assert block.efpa_node == 5
        assert block.efpa_link == 10

    def test_set_pool_name(self) -> None:
        """Test setting pool name."""
        block = RBDBlockObj()
        block.set_pool_name("SparePool1")
        assert block.pool_name == "SparePool1"

    def test_set_interrupt_reason(self) -> None:
        """Test setting interrupt reason."""
        block = RBDBlockObj()
        block.set_interrupt_reason("Switched_Off")
        assert block.interrupt_reason == "Switched_Off"

    def test_reset_stats(self) -> None:
        """Test resetting statistics."""
        block = RBDBlockObj()
        block.failure_counter = 10
        block.discarded_failures = 5

        block.reset_stats()

        assert block.failure_counter == 0
        assert block.discarded_failures == 0
