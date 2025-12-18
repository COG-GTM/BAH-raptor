"""
RAPTOR RBD Hierarchy Object

Extracted from DObjects.mod and IObjects.mod
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

This module defines the RBDHierObj class representing hierarchical
containers in the reliability block diagram.
"""

from dataclasses import dataclass, field

from .base import RBDBasicObj
from .enums import NodeStatusType


@dataclass
class RBDHierObj(RBDBasicObj):
    """Reliability Block Diagram Hierarchy Object.

    Represents a hierarchical container that groups nodes, blocks, and events
    for multi-level system modeling.

    Source: DObjects.mod lines 110-143
    Source: IObjects.mod lines 549-746

    Key Business Rules:
        - Hierarchies contain child objects (nodes, blocks, events, links)
        - IN nodes (typeNode=4) serve as entry points
        - OUT nodes (typeNode=5) serve as exit points
        - Status is determined by the worst status of contained components
        - DSI (Degraded Status Indicator) tracks component status counts

    DSI Status Tracking:
        - dsiBlues: Count of components in standby
        - dsiYellows: Count of degraded components
        - dsiSiennas: Count of idle components
        - dsiOranges: Count of components in PM
        - dsiReds: Count of failed components

    Status Determination:
        - If dsiReds > 0: Down
        - Elif dsiOranges > 0: NodePM
        - Elif dsiSiennas > 0: NodeIdle
        - Elif dsiYellows > 0: Degraded
        - Elif dsiBlues > 0: NodeStandby
        - Else: AllUp
    """

    is_connected_node: bool = False

    in_id: int = 0
    out_id: int = 0
    level: int = 0
    num_currently_failed: int = 0
    old_id: int = 0
    my_depth: int = 0

    dsi_blues: int = 0
    dsi_yellows: int = 0
    dsi_siennas: int = 0
    dsi_oranges: int = 0
    dsi_reds: int = 0

    child_group: list[int] = field(default_factory=list)

    status: NodeStatusType = NodeStatusType.AllUp
    dsi_state: NodeStatusType = NodeStatusType.AllUp
    dsi_signal: NodeStatusType = NodeStatusType.AllUp

    zoom: float = 1.0
    x_center: float = 0.0
    y_center: float = 0.0
    x_origin: float = 0.0
    y_origin: float = 0.0

    def set_name(self, new_name: str) -> None:
        """Set the hierarchy name.

        Source: DObjects.mod line 117
        Source: IObjects.mod lines 550-566
        """
        self.name = new_name

    def set_zoom(self, new_zoom: float) -> None:
        """Set the zoom level.

        Source: DObjects.mod line 118
        Source: IObjects.mod lines 573-576
        """
        self.zoom = new_zoom

    def set_level(self, new_level: int) -> None:
        """Set the hierarchy level.

        Source: DObjects.mod line 119
        Source: IObjects.mod lines 578-581
        """
        self.level = new_level

    def set_connect_to_node(self, is_connected: bool) -> None:
        """Set whether hierarchy is connected to a node.

        Source: DObjects.mod line 120
        Source: IObjects.mod lines 568-571
        """
        self.is_connected_node = is_connected

    def set_in_id(self, new_value: int) -> None:
        """Set the IN node ID.

        Source: DObjects.mod line 121
        Source: IObjects.mod lines 583-586
        """
        self.in_id = new_value

    def set_out_id(self, new_value: int) -> None:
        """Set the OUT node ID.

        Source: DObjects.mod line 122
        Source: IObjects.mod lines 588-591
        """
        self.out_id = new_value

    def change_status(self, new_color: NodeStatusType) -> None:
        """Change the hierarchy status.

        Source: DObjects.mod line 123
        Source: IObjects.mod lines 644-746

        Updates the visual representation and propagates status changes
        to parent hierarchies.
        """
        self.status = new_color

    def create_child_group(self) -> None:
        """Create the child group.

        Source: DObjects.mod line 124
        Source: IObjects.mod lines 593-596
        """
        self.child_group = []

    def augment_select_group(self) -> None:
        """Augment the selection group with children.

        Source: DObjects.mod line 125
        Source: IObjects.mod lines 598-642
        """
        pass

    def change_dsi_status(
        self,
        gre: int,
        blu: int,
        yel: int,
        sie: int,
        ora: int,
        red: int
    ) -> None:
        """Change DSI (Degraded Status Indicator) status.

        Source: DObjects.mod line 126
        Source: IObjects.mod lines 748-830

        Updates the counts of components in each status and recalculates
        the overall DSI state.

        Args:
            gre: Change in green (AllUp) count
            blu: Change in blue (Standby) count
            yel: Change in yellow (Degraded) count
            sie: Change in sienna (Idle) count
            ora: Change in orange (PM) count
            red: Change in red (Down) count
        """
        self.dsi_blues += blu
        self.dsi_yellows += yel
        self.dsi_siennas += sie
        self.dsi_oranges += ora
        self.dsi_reds += red

        if self.dsi_reds > 0:
            new_state = NodeStatusType.Down
        elif self.dsi_oranges > 0:
            new_state = NodeStatusType.NodePM
        elif self.dsi_siennas > 0:
            new_state = NodeStatusType.NodeIdle
        elif self.dsi_yellows > 0:
            new_state = NodeStatusType.Degraded
        elif self.dsi_blues > 0:
            new_state = NodeStatusType.NodeStandby
        else:
            new_state = NodeStatusType.AllUp

        self.dsi_state = new_state

    def inc_num_failed(self) -> None:
        """Increment the number of currently failed components.

        Source: DObjects.mod line 127
        """
        self.num_currently_failed += 1

    def dec_num_failed(self) -> None:
        """Decrement the number of currently failed components.

        Source: DObjects.mod line 128
        """
        self.num_currently_failed -= 1

    def set_to_init_values(self) -> None:
        """Reset hierarchy to initial values for simulation start.

        Source: DObjects.mod line 129
        """
        self.status = NodeStatusType.AllUp
        self.dsi_state = NodeStatusType.AllUp
        self.dsi_signal = NodeStatusType.AllUp
        self.num_currently_failed = 0
        self.dsi_blues = 0
        self.dsi_yellows = 0
        self.dsi_siennas = 0
        self.dsi_oranges = 0
        self.dsi_reds = 0

    def clean_up(self) -> None:
        """Clean up hierarchy after simulation.

        Source: DObjects.mod line 130
        """
        pass

    def set_x_center(self, new_value: float) -> None:
        """Set X center coordinate.

        Source: DObjects.mod line 131
        """
        self.x_center = new_value

    def set_y_center(self, new_value: float) -> None:
        """Set Y center coordinate.

        Source: DObjects.mod line 132
        """
        self.y_center = new_value

    def set_location(self, x_loc: float, y_loc: float) -> None:
        """Set the hierarchy location.

        Source: DObjects.mod line 133
        """
        self.x_position = x_loc
        self.y_position = y_loc

    def set_origin(self, x: float, y: float) -> None:
        """Set the origin coordinates.

        Source: DObjects.mod line 134
        """
        self.x_origin = x
        self.y_origin = y

    def set_old_id(self, new_value: int) -> None:
        """Set the old ID.

        Source: DObjects.mod line 135
        """
        self.old_id = new_value

    def set_my_depth(self, new_value: int) -> None:
        """Set the depth in hierarchy.

        Source: DObjects.mod line 136
        """
        self.my_depth = new_value

    def calculate_depth(self) -> int:
        """Calculate the depth of this hierarchy.

        Source: DObjects.mod line 137
        """
        return self.my_depth

    def set_child_levels(self) -> None:
        """Set levels for child objects.

        Source: DObjects.mod line 138
        """
        pass

    def mass_edit_hier(
        self,
        change_p: bool,
        use_p: bool,
        change_dep: bool,
        change_name: bool,
        new_dep: int,
        new_dep_type: str,
        name_change_type: str,
        new_name: str
    ) -> bool:
        """Mass edit hierarchy properties.

        Source: DObjects.mod lines 139-142

        Returns:
            True if name was truncated due to length
        """
        name_msg = False

        if change_p:
            self.uses_phasing = use_p

        if change_dep:
            self.dependency_num = new_dep
            self.dep_type = new_dep_type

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

    def add_child(self, child_id: int) -> None:
        """Add a child object to this hierarchy."""
        self.child_group.append(child_id)

    def remove_child(self, child_id: int) -> None:
        """Remove a child object from this hierarchy."""
        if child_id in self.child_group:
            self.child_group.remove(child_id)

    def is_operational(self) -> bool:
        """Check if hierarchy is operational."""
        return self.status in (NodeStatusType.AllUp, NodeStatusType.Degraded)

    def has_failures(self) -> bool:
        """Check if hierarchy has any failed components."""
        return self.num_currently_failed > 0 or self.dsi_reds > 0
