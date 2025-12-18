"""
Unit tests for RAPTOR enumerations.

Tests the enum definitions extracted from DObjects.mod.
"""


from raptor.models.enums import (
    ActiveStatusType,
    BlockStatusType,
    DirectionType,
    DistributionType,
    EventStatusType,
    LinkStatusType,
    NodeStatusType,
    NodeType,
    SparingType,
    SystemStatusType,
)


class TestDirectionType:
    """Tests for DirectionType enum."""

    def test_direction_values_exist(self) -> None:
        """Test that all direction values are defined."""
        assert DirectionType.INTO is not None
        assert DirectionType.OUTOF is not None
        assert DirectionType.MINUS_INTO is not None
        assert DirectionType.MINUS_OUTOF is not None

    def test_direction_count(self) -> None:
        """Test that there are exactly 4 direction types."""
        assert len(DirectionType) == 4


class TestBlockStatusType:
    """Tests for BlockStatusType enum."""

    def test_block_status_values_exist(self) -> None:
        """Test that all block status values are defined."""
        assert BlockStatusType.Running is not None
        assert BlockStatusType.Repairing is not None
        assert BlockStatusType.Done is not None
        assert BlockStatusType.Idle is not None
        assert BlockStatusType.Standby is not None
        assert BlockStatusType.Workspace is not None
        assert BlockStatusType.PM is not None
        assert BlockStatusType.PMhold is not None
        assert BlockStatusType.RepHold is not None

    def test_block_status_count(self) -> None:
        """Test that there are exactly 9 block status types."""
        assert len(BlockStatusType) == 9


class TestEventStatusType:
    """Tests for EventStatusType enum."""

    def test_event_status_values_exist(self) -> None:
        """Test that all event status values are defined."""
        assert EventStatusType.Armed is not None
        assert EventStatusType.Success is not None
        assert EventStatusType.Failure is not None

    def test_event_status_count(self) -> None:
        """Test that there are exactly 3 event status types."""
        assert len(EventStatusType) == 3


class TestNodeStatusType:
    """Tests for NodeStatusType enum."""

    def test_node_status_values_exist(self) -> None:
        """Test that all node status values are defined."""
        assert NodeStatusType.AllUp is not None
        assert NodeStatusType.NodeStandby is not None
        assert NodeStatusType.Degraded is not None
        assert NodeStatusType.NodeIdle is not None
        assert NodeStatusType.NodePM is not None
        assert NodeStatusType.Down is not None

    def test_node_status_count(self) -> None:
        """Test that there are exactly 6 node status types."""
        assert len(NodeStatusType) == 6


class TestLinkStatusType:
    """Tests for LinkStatusType enum."""

    def test_link_status_values_exist(self) -> None:
        """Test that all link status values are defined."""
        assert LinkStatusType.LinkUp is not None
        assert LinkStatusType.LinkDown is not None
        assert LinkStatusType.LinkIdle is not None
        assert LinkStatusType.LinkStandby is not None
        assert LinkStatusType.LinkPM is not None
        assert LinkStatusType.LinkDone is not None

    def test_link_status_count(self) -> None:
        """Test that there are exactly 6 link status types."""
        assert len(LinkStatusType) == 6


class TestActiveStatusType:
    """Tests for ActiveStatusType enum."""

    def test_active_status_values_exist(self) -> None:
        """Test that all active status values are defined."""
        assert ActiveStatusType.Active is not None
        assert ActiveStatusType.Cut is not None
        assert ActiveStatusType.Linked is not None

    def test_active_status_count(self) -> None:
        """Test that there are exactly 3 active status types."""
        assert len(ActiveStatusType) == 3


class TestSparingType:
    """Tests for SparingType enum."""

    def test_sparing_values_exist(self) -> None:
        """Test that all sparing values are defined."""
        assert SparingType.Infinite is not None
        assert SparingType.Custom is not None
        assert SparingType.SparePool is not None
        assert SparingType.ColdPool is not None
        assert SparingType.Resource is not None
        assert SparingType.NoSpares is not None

    def test_sparing_count(self) -> None:
        """Test that there are exactly 6 sparing types."""
        assert len(SparingType) == 6


class TestSystemStatusType:
    """Tests for SystemStatusType enum."""

    def test_system_status_values_exist(self) -> None:
        """Test that all system status values are defined."""
        assert SystemStatusType.GGreen is not None
        assert SystemStatusType.YYellow is not None
        assert SystemStatusType.RRed is not None
        assert SystemStatusType.DDone is not None

    def test_system_status_count(self) -> None:
        """Test that there are exactly 4 system status types."""
        assert len(SystemStatusType) == 4


class TestDistributionType:
    """Tests for DistributionType enum."""

    def test_distribution_values_exist(self) -> None:
        """Test that key distribution values are defined."""
        assert DistributionType.Exponential == 4
        assert DistributionType.Normal == 7
        assert DistributionType.Weibull == 1
        assert DistributionType.Lognormal == 2
        assert DistributionType.Uniform == 19
        assert DistributionType.Fixed == 203

    def test_distribution_is_int_enum(self) -> None:
        """Test that distribution values are integers."""
        assert isinstance(DistributionType.Exponential.value, int)
        assert isinstance(DistributionType.Normal.value, int)


class TestNodeType:
    """Tests for NodeType enum."""

    def test_node_type_values(self) -> None:
        """Test that node type values match expected integers."""
        assert NodeType.Start == 1
        assert NodeType.End == 2
        assert NodeType.KofN == 3
        assert NodeType.Connector == 4

    def test_node_type_count(self) -> None:
        """Test that there are exactly 4 node types."""
        assert len(NodeType) == 4
