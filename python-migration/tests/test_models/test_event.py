"""
Unit tests for RBDEventObj.

Tests the event object implementation extracted from DObjects.mod and IObjects.mod.
"""


from raptor.models.enums import ActiveStatusType, EventStatusType
from raptor.models.event import RBDEventObj


class TestRBDEventObjCreation:
    """Tests for RBDEventObj creation and initialization."""

    def test_default_creation(self) -> None:
        """Test creating an event with default values."""
        event = RBDEventObj()
        assert event.id == 0
        assert event.name == "unnamed"
        assert event.op_status == EventStatusType.Armed
        assert event.active_status == ActiveStatusType.Active

    def test_creation_with_values(self) -> None:
        """Test creating an event with custom values."""
        event = RBDEventObj(
            id=1,
            name="TestEvent",
            fail_mean=200.0,
            operating_cost=50.0,
        )
        assert event.id == 1
        assert event.name == "TestEvent"
        assert event.fail_mean == 200.0
        assert event.operating_cost == 50.0


class TestRBDEventObjSetters:
    """Tests for RBDEventObj setter methods."""

    def test_set_init_name(self) -> None:
        """Test setting initial name."""
        event = RBDEventObj()
        event.set_init_name("NewEvent")
        assert event.name == "NewEvent"

    def test_set_event_data(self) -> None:
        """Test setting all event data."""
        event = RBDEventObj()
        event.set_event_data(
            uses_phase=True,
            f_dist=4,
            f_strm=1,
            op_cost=100.0,
            rep_cost=50.0,
            init_cost=1000.0,
            f_val=500.0,
            e_name="ConfiguredEvent",
            comm="Test comment"
        )
        assert event.uses_phasing is True
        assert event.fail_distro == 4
        assert event.fail_stream == 1
        assert event.operating_cost == 100.0
        assert event.repairing_cost == 50.0
        assert event.initial_cost == 1000.0
        assert event.fail_vals == [500.0]
        assert event.name == "ConfiguredEvent"
        assert event.comment == "Test comment"

    def test_set_new_event_params(self) -> None:
        """Test setting new event parameters."""
        event = RBDEventObj()
        event.set_new_event_params(750.0)
        assert event.fail_vals == [750.0]

    def test_set_connect_to_node(self) -> None:
        """Test setting connected to node flag."""
        event = RBDEventObj()
        event.set_connect_to_node(True)
        assert event.is_connected_node is True

    def test_copy_rest_of_data(self) -> None:
        """Test copying remaining data."""
        event = RBDEventObj()
        event.copy_rest_of_data(2, 3, 100.0, 200.0)
        assert event.connect_into_num == 2
        assert event.connect_out_of_num == 3
        assert event.x_position == 100.0
        assert event.y_position == 200.0


class TestRBDEventObjDistributionSetters:
    """Tests for RBDEventObj distribution setters."""

    def test_set_fail_distro(self) -> None:
        """Test setting failure distribution."""
        event = RBDEventObj()
        event.set_fail_distro(7)
        assert event.fail_distro == 7

    def test_set_fail_vals(self) -> None:
        """Test setting failure values."""
        event = RBDEventObj()
        event.set_fail_vals(250.0)
        assert event.fail_vals == [250.0]

    def test_set_fail_stream(self) -> None:
        """Test setting failure stream."""
        event = RBDEventObj()
        event.set_fail_stream(3)
        assert event.fail_stream == 3


class TestRBDEventObjCostSetters:
    """Tests for RBDEventObj cost setters."""

    def test_set_initial_cost(self) -> None:
        """Test setting initial cost."""
        event = RBDEventObj()
        event.set_initial_cost(5000.0)
        assert event.initial_cost == 5000.0

    def test_set_operating_cost(self) -> None:
        """Test setting operating cost."""
        event = RBDEventObj()
        event.set_operating_cost(75.0)
        assert event.operating_cost == 75.0

    def test_set_repairing_cost(self) -> None:
        """Test setting repairing cost."""
        event = RBDEventObj()
        event.set_repairing_cost(150.0)
        assert event.repairing_cost == 150.0


class TestRBDEventObjPhasing:
    """Tests for RBDEventObj phasing functionality."""

    def test_set_phases(self) -> None:
        """Test setting phases."""
        event = RBDEventObj()
        event.set_phases(True, [1.0, 0.5, 0.8], ["A", "L", "C"])
        assert event.uses_phasing is True
        assert event.phase_value == [1.0, 0.5, 0.8]
        assert event.phase_type == ["A", "L", "C"]

    def test_change_phases_to_linked(self) -> None:
        """Test phase change to Linked."""
        event = RBDEventObj()
        event.change_phases(1.0, 0.5, "A", "L")
        assert event.active_status == ActiveStatusType.Linked

    def test_change_phases_to_cut(self) -> None:
        """Test phase change to Cut."""
        event = RBDEventObj()
        event.change_phases(1.0, 0.5, "A", "C")
        assert event.active_status == ActiveStatusType.Cut

    def test_change_phases_to_active(self) -> None:
        """Test phase change to Active."""
        event = RBDEventObj()
        event.change_phases(1.0, 0.5, "L", "A")
        assert event.active_status == ActiveStatusType.Active


class TestRBDEventObjStateTransitions:
    """Tests for RBDEventObj state transitions."""

    def test_change_event_state(self) -> None:
        """Test changing event state."""
        event = RBDEventObj()
        event.change_event_state(
            EventStatusType.Success,
            ActiveStatusType.Active,
            "Event triggered"
        )
        assert event.op_status == EventStatusType.Success
        assert event.old_status == EventStatusType.Armed
        assert event.active_status == ActiveStatusType.Active

    def test_set_op_status_from_string(self) -> None:
        """Test setting operational status from string."""
        event = RBDEventObj()

        event.set_op_status("Armed")
        assert event.op_status == EventStatusType.Armed

        event.set_op_status("Success")
        assert event.op_status == EventStatusType.Success

        event.set_op_status("Failure")
        assert event.op_status == EventStatusType.Failure


class TestRBDEventObjInitialization:
    """Tests for RBDEventObj initialization methods."""

    def test_initialize(self) -> None:
        """Test event initialization."""
        event = RBDEventObj()
        event.failure_counter = 10
        event.discarded_failures = 5

        event.initialize()

        assert event.failure_counter == 0
        assert event.discarded_failures == 0

    def test_set_to_init_values(self) -> None:
        """Test resetting to initial values."""
        event = RBDEventObj()
        event.op_status = EventStatusType.Failure
        event.active_status = ActiveStatusType.Cut
        event.failure_counter = 10
        event.state_start_time = 100.0

        event.set_to_init_values()

        assert event.op_status == EventStatusType.Armed
        assert event.active_status == ActiveStatusType.Active
        assert event.failure_counter == 0
        assert event.state_start_time == 0.0

    def test_reset_stats(self) -> None:
        """Test resetting statistics."""
        event = RBDEventObj()
        event.failure_counter = 10
        event.discarded_failures = 5

        event.reset_stats()

        assert event.failure_counter == 0
        assert event.discarded_failures == 0


class TestRBDEventObjMassEdit:
    """Tests for RBDEventObj mass edit functionality."""

    def test_mass_edit_phasing(self) -> None:
        """Test mass edit phasing."""
        event = RBDEventObj()
        event.mass_edit_event(False, True, True, False, False, 0, 0.0, "", "")
        assert event.uses_phasing is True

    def test_mass_edit_stream(self) -> None:
        """Test mass edit stream."""
        event = RBDEventObj()
        event.mass_edit_event(False, False, False, True, False, 5, 0.0, "", "")
        assert event.fail_stream == 5

    def test_mass_edit_fail_val(self) -> None:
        """Test mass edit failure value."""
        event = RBDEventObj()
        event.mass_edit_event(True, False, False, False, False, 0, 300.0, "", "")
        assert event.fail_vals == [300.0]

    def test_mass_edit_name_prefix(self) -> None:
        """Test mass edit name with prefix."""
        event = RBDEventObj()
        event.name = "Event"
        result = event.mass_edit_event(False, False, False, False, True, 0, 0.0, "prefix", "Pre_")
        assert event.name == "Pre_Event"
        assert result is False

    def test_mass_edit_name_suffix(self) -> None:
        """Test mass edit name with suffix."""
        event = RBDEventObj()
        event.name = "Event"
        result = event.mass_edit_event(False, False, False, False, True, 0, 0.0, "suffix", "_Suf")
        assert event.name == "Event_Suf"
        assert result is False

    def test_mass_edit_name_replace(self) -> None:
        """Test mass edit name with replace."""
        event = RBDEventObj()
        event.name = "Event"
        result = event.mass_edit_event(False, False, False, False, True, 0, 0.0, "replace", "NewEvent")
        assert event.name == "NewEvent"
        assert result is False

    def test_mass_edit_name_too_long(self) -> None:
        """Test mass edit name truncation warning."""
        event = RBDEventObj()
        event.name = "Event"
        result = event.mass_edit_event(
            False, False, False, False, True, 0, 0.0, "prefix",
            "VeryLongPrefixThatWillExceedLimit"
        )
        assert event.name == "Event"
        assert result is True


class TestRBDEventObjEFPAValues:
    """Tests for RBDEventObj EFPA value setters."""

    def test_set_efpa_values(self) -> None:
        """Test setting EFPA values."""
        event = RBDEventObj()
        event.set_efpa_values(10, 20)
        assert event.efpa_node == 10
        assert event.efpa_link == 20


class TestRBDEventObjHelpers:
    """Tests for RBDEventObj helper methods."""

    def test_is_armed(self) -> None:
        """Test armed status check."""
        event = RBDEventObj()
        event.op_status = EventStatusType.Armed
        assert event.is_armed() is True

        event.op_status = EventStatusType.Success
        assert event.is_armed() is False

    def test_is_success(self) -> None:
        """Test success status check."""
        event = RBDEventObj()
        event.op_status = EventStatusType.Success
        assert event.is_success() is True

        event.op_status = EventStatusType.Armed
        assert event.is_success() is False

    def test_is_failure(self) -> None:
        """Test failure status check."""
        event = RBDEventObj()
        event.op_status = EventStatusType.Failure
        assert event.is_failure() is True

        event.op_status = EventStatusType.Armed
        assert event.is_failure() is False
