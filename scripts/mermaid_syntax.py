#!/usr/bin/env python3
"""
Mermaid Flowchart Syntax Parser
Handles all Mermaid flowchart syntax based on official documentation:
https://mermaid.js.org/syntax/flowchart.html
"""

import re
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum


class NodeShape(Enum):
    """Node shapes supported by Mermaid"""
    RECTANGLE = "rectangle"           # [text]
    ROUND_EDGES = "round_edges"       # (text)
    STADIUM = "stadium"               # ([text])
    SUBROUTINE = "subroutine"         # [[text]]
    CYLINDRICAL = "cylindrical"       # [(text)]
    CIRCLE = "circle"                 # ((text))
    ASYMMETRIC = "asymmetric"         # >text]
    RHOMBUS = "rhombus"               # {text}
    HEXAGON = "hexagon"               # {{text}}
    PARALLELOGRAM = "parallelogram"   # [/text/]
    PARALLELOGRAM_ALT = "parallelogram_alt"  # [\text\]
    TRAPEZOID = "trapezoid"           # [/text\]
    TRAPEZOID_ALT = "trapezoid_alt"   # [\text/]
    DOUBLE_CIRCLE = "double_circle"   # (((text)))


class NodeType(Enum):
    """Semantic node types for code generation"""
    START = "start"
    END = "end"
    PROCESS = "process"
    DECISION = "decision"
    INPUT_OUTPUT = "io"
    SUBROUTINE = "subroutine"
    DATA = "data"


class LinkType(Enum):
    """Link/Edge types in Mermaid"""
    ARROW = "-->"
    OPEN = "---"
    DOTTED = "-.->"
    THICK = "==>"
    INVISIBLE = "~~~"
    CIRCLE = "--o"
    CROSS = "--x"
    MULTI_ARROW = "--->"


class Direction(Enum):
    """Flowchart direction"""
    TOP_BOTTOM = "TB"
    TOP_DOWN = "TD"
    BOTTOM_TOP = "BT"
    LEFT_RIGHT = "LR"
    RIGHT_LEFT = "RL"


@dataclass
class Node:
    """Represents a flowchart node"""
    id: str
    label: str
    shape: NodeShape
    type: NodeType
    connections: List[Tuple[str, Optional[str], LinkType]] = field(default_factory=list)
    style: Optional[str] = None
    class_name: Optional[str] = None


@dataclass
class Subgraph:
    """Represents a subgraph"""
    id: str
    title: str
    nodes: List[str] = field(default_factory=list)
    direction: Optional[Direction] = None


class MermaidSyntaxParser:
    """Comprehensive Mermaid flowchart syntax parser"""

    NODE_PATTERNS = [
        (r'(\w+)\(\(\(([^)]+)\)\)\)', NodeShape.DOUBLE_CIRCLE),
        (r'(\w+)\(\(([^)]+)\)\)', NodeShape.CIRCLE),
        (r'(\w+)\[\(([^\)]+)\)\]', NodeShape.CYLINDRICAL),
        (r'(\w+)\[\[([^\]]+)\]\]', NodeShape.SUBROUTINE),
        (r'(\w+)\{\{([^}]+)\}\}', NodeShape.HEXAGON),
        (r'(\w+)\{([^}]+)\}', NodeShape.RHOMBUS),
        (r'(\w+)\[/([^/]+)/\]', NodeShape.PARALLELOGRAM),
        (r'(\w+)\[\\([^\\]+)\\\]', NodeShape.PARALLELOGRAM_ALT),
        (r'(\w+)\[/([^\\]+)\\\]', NodeShape.TRAPEZOID),
        (r'(\w+)\[\\([^/]+)/\]', NodeShape.TRAPEZOID_ALT),
        (r'(\w+)>([^\]]+)\]', NodeShape.ASYMMETRIC),
        (r'(\w+)\(([^\)]+)\)', NodeShape.ROUND_EDGES),
        (r'(\w+)\[([^\]]+)\]', NodeShape.RECTANGLE),
    ]

    LINK_PATTERNS = [
        (r'--->', LinkType.MULTI_ARROW),
        (r'==+>', LinkType.THICK),
        (r'-\.->', LinkType.DOTTED),
        (r'-->', LinkType.ARROW),
        (r'---', LinkType.OPEN),
        (r'~~~', LinkType.INVISIBLE),
        (r'--o', LinkType.CIRCLE),
        (r'--x', LinkType.CROSS),
    ]

    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.subgraphs: Dict[str, Subgraph] = {}
        self.direction: Direction = Direction.TOP_BOTTOM
        self.start_node: Optional[str] = None
        self.current_subgraph: Optional[str] = None

    def parse(self, mermaid_text: str) -> Dict[str, Node]:
        """Parse Mermaid flowchart text and return nodes"""
        lines = mermaid_text.strip().split('\n')

        for line in lines:
            line = line.strip()
            if not line or line.startswith('%%'):
                continue

            if line.startswith(('flowchart', 'graph')):
                self._parse_direction(line)
                continue

            if line.startswith('subgraph'):
                self._parse_subgraph_start(line)
                continue

            if line == 'end' and self.current_subgraph:
                self.current_subgraph = None
                continue

            self._parse_connection_line(line)

        return self.nodes

    def _parse_direction(self, line: str):
        for direction in Direction:
            if direction.value in line:
                self.direction = direction
                break

    def _parse_subgraph_start(self, line: str):
        match = re.match(r'subgraph\s+(\w+)\s*\[?"?([^"\]]*)"?\]?', line)
        if match:
            subgraph_id = match.group(1)
            title = match.group(2) or subgraph_id
            self.subgraphs[subgraph_id] = Subgraph(subgraph_id, title)
            self.current_subgraph = subgraph_id

    def _parse_connection_line(self, line: str):
        link_type = LinkType.ARROW
        link_pattern = None

        for pattern, ltype in self.LINK_PATTERNS:
            if re.search(pattern, line):
                link_type = ltype
                link_pattern = pattern
                break

        if not link_pattern:
            self._extract_standalone_node(line)
            return

        parts = re.split(link_pattern, line)
        if len(parts) < 2:
            return

        source_part = parts[0].strip()
        source_id = self._extract_node_from_part(source_part)

        target_part = parts[1].strip()
        condition = None

        condition_match = re.match(r'\|([^|]+)\|\s*(.+)', target_part)
        if condition_match:
            condition = condition_match.group(1).strip()
            target_part = condition_match.group(2).strip()

        target_id = self._extract_node_from_part(target_part)

        if source_id and target_id and source_id in self.nodes:
            self.nodes[source_id].connections.append((target_id, condition, link_type))

    def _extract_node_from_part(self, part: str) -> Optional[str]:
        for pattern, shape in self.NODE_PATTERNS:
            match = re.search(pattern, part)
            if match:
                node_id = match.group(1)
                label = match.group(2).strip()

                if node_id not in self.nodes:
                    node_type = self._infer_node_type(label, shape)
                    self.nodes[node_id] = Node(
                        id=node_id,
                        label=label,
                        shape=shape,
                        type=node_type
                    )

                    if not self.start_node and node_type == NodeType.START:
                        self.start_node = node_id

                    if self.current_subgraph:
                        self.subgraphs[self.current_subgraph].nodes.append(node_id)
                return node_id

        simple_id = re.match(r'^(\w+)$', part.strip())
        if simple_id:
            return simple_id.group(1)
        return None

    def _extract_standalone_node(self, line: str):
        for pattern, shape in self.NODE_PATTERNS:
            match = re.search(pattern, line)
            if match:
                node_id = match.group(1)
                label = match.group(2).strip()

                if node_id not in self.nodes:
                    node_type = self._infer_node_type(label, shape)
                    self.nodes[node_id] = Node(
                        id=node_id,
                        label=label,
                        shape=shape,
                        type=node_type
                    )

                    if not self.start_node and node_type == NodeType.START:
                        self.start_node = node_id
                break

    def _infer_node_type(self, label: str, shape: NodeShape) -> NodeType:
        label_lower = label.lower()
        if any(k in label_lower for k in ['start', 'begin', 'init']):
            return NodeType.START
        if any(k in label_lower for k in ['end', 'stop', 'finish', 'exit']):
            return NodeType.END
        if any(k in label_lower for k in ['input', 'read', 'output', 'print', 'write']):
            return NodeType.INPUT_OUTPUT

        if shape == NodeShape.RHOMBUS:
            return NodeType.DECISION
        if shape in [NodeShape.CIRCLE, NodeShape.DOUBLE_CIRCLE]:
            return NodeType.START if not self.start_node else NodeType.END
        if shape == NodeShape.SUBROUTINE:
            return NodeType.SUBROUTINE
        if shape in [NodeShape.PARALLELOGRAM, NodeShape.PARALLELOGRAM_ALT]:
            return NodeType.INPUT_OUTPUT
        if shape == NodeShape.CYLINDRICAL:
            return NodeType.DATA

        return NodeType.PROCESS

    def get_start_node(self) -> Optional[str]:
        if self.start_node:
            return self.start_node

        incoming = set()
        for node in self.nodes.values():
            for target_id, _, _ in node.connections:
                incoming.add(target_id)

        for node_id in self.nodes:
            if node_id not in incoming:
                return node_id

        return list(self.nodes.keys())[0] if self.nodes else None

    def validate(self) -> List[str]:
        warnings = []

        reachable = self._get_reachable_nodes()
        for node_id in self.nodes:
            if node_id not in reachable:
                warnings.append(f"Warning: Node '{node_id}' is unreachable")

        for node_id, node in self.nodes.items():
            if not node.connections and node.type != NodeType.END:
                warnings.append(f"Warning: Node '{node_id}' has no outgoing connections")

        for node_id, node in self.nodes.items():
            if node.type == NodeType.DECISION and len(node.connections) < 2:
                warnings.append(f"Warning: Decision node '{node_id}' should have at least 2 branches")

        return warnings

    def _get_reachable_nodes(self) -> Set[str]:
        start = self.get_start_node()
        if not start:
            return set()

        reachable = set()
        to_visit = [start]

        while to_visit:
            current = to_visit.pop()
            if current in reachable or current not in self.nodes:
                continue

            reachable.add(current)
            for target_id, _, _ in self.nodes[current].connections:
                if target_id not in reachable:
                    to_visit.append(target_id)

        return reachable
