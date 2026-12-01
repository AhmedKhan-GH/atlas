"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import {
  forceCenter,
  forceCollide,
  forceLink,
  forceManyBody,
  forceSimulation,
  forceX,
  forceY,
  type Simulation,
  type SimulationLinkDatum,
  type SimulationNodeDatum,
} from "d3-force";
import { graphHighlight, type ConceptGraph, type GraphEdge, type GraphNode } from "@/lib/concept-map";
import { TREATMENT_ROLES, type TreatmentRole } from "@/lib/treatments";

const WIDTH = 1200;
const HEIGHT = 680;
const ROLE_NAMES: Record<TreatmentRole, string> = {
  introduces: "Introduces",
  formalizes: "Formalizes",
  applies: "Applies",
  reviews: "Reviews",
  assumes: "Assumes",
};

type LayoutNode = GraphNode & SimulationNodeDatum;
type LayoutEdge = Omit<GraphEdge, "source" | "target"> & SimulationLinkDatum<LayoutNode>;
type Layout = { nodes: LayoutNode[]; edges: LayoutEdge[] };
type View = { x: number; y: number; k: number };
type Point = { x: number; y: number };

function svgPoint(svg: SVGSVGElement, clientX: number, clientY: number): Point {
  const matrix = svg.getScreenCTM();
  if (matrix) {
    const point = svg.createSVGPoint();
    point.x = clientX;
    point.y = clientY;
    const local = point.matrixTransform(matrix.inverse());
    return { x: local.x, y: local.y };
  }
  const bounds = svg.getBoundingClientRect();
  return { x: ((clientX - bounds.left) / bounds.width) * WIDTH, y: ((clientY - bounds.top) / bounds.height) * HEIGHT };
}

function zoomAt(view: View, point: Point, factor: number): View {
  const k = Math.max(0.35, Math.min(4, view.k * factor));
  const scale = k / view.k;
  return { k, x: point.x - (point.x - view.x) * scale, y: point.y - (point.y - view.y) * scale };
}

function edgeGeometry(edge: LayoutEdge) {
  if (typeof edge.source !== "object" || typeof edge.target !== "object") return null;
  const source = edge.source;
  const target = edge.target;
  const sx = source.x ?? 0;
  const sy = source.y ?? 0;
  const tx = target.x ?? 0;
  const ty = target.y ?? 0;
  const dx = tx - sx;
  const dy = ty - sy;
  const distance = Math.hypot(dx, dy) || 1;
  const sourceGap = source.radius + 2;
  const targetGap = target.radius + (edge.kind === "depends-on" ? 9 : 2);
  return {
    x1: sx + (dx / distance) * sourceGap,
    y1: sy + (dy / distance) * sourceGap,
    x2: tx - (dx / distance) * targetGap,
    y2: ty - (dy / distance) * targetGap,
  };
}

export function ConceptMap({ graph }: { graph: ConceptGraph }) {
  const router = useRouter();
  const svgRef = useRef<SVGSVGElement>(null);
  const simulationRef = useRef<Simulation<LayoutNode, LayoutEdge> | null>(null);
  const viewRef = useRef<View>({ x: 0, y: 0, k: 1 });
  const dragRef = useRef<{
    pointerId: number;
    node: LayoutNode;
    offset: Point;
    start: Point;
    moved: boolean;
  } | null>(null);
  const panRef = useRef<{ pointerId: number; start: Point; view: View } | null>(null);
  const suppressClick = useRef(false);
  const [layout, setLayout] = useState<Layout>({ nodes: [], edges: [] });
  const [view, setView] = useState<View>({ x: 0, y: 0, k: 1 });
  const [showBooks, setShowBooks] = useState(true);
  const [hovered, setHovered] = useState<string | null>(null);
  const [focused, setFocused] = useState<string | null>(null);
  const [reducedMotion, setReducedMotion] = useState(false);
  viewRef.current = view;

  const visibleGraph = useMemo(() => {
    const nodes = graph.nodes.filter((node) => showBooks || node.kind === "concept");
    const ids = new Set(nodes.map((node) => node.id));
    return { nodes, edges: graph.edges.filter((edge) => ids.has(edge.source) && ids.has(edge.target)) };
  }, [graph, showBooks]);

  useEffect(() => {
    const query = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReducedMotion(query.matches);
    update();
    query.addEventListener("change", update);
    return () => query.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    const nodes: LayoutNode[] = visibleGraph.nodes.map((node, index) => {
      const angle = index * 2.399963;
      const radius = 35 + Math.sqrt(index) * 55;
      return { ...node, x: WIDTH / 2 + Math.cos(angle) * radius, y: HEIGHT / 2 + Math.sin(angle) * radius };
    });
    const edges: LayoutEdge[] = visibleGraph.edges.map((edge) => ({ ...edge }));
    const simulation = forceSimulation<LayoutNode>(nodes)
      .force(
        "link",
        forceLink<LayoutNode, LayoutEdge>(edges)
          .id((node) => node.id)
          .distance((edge) => (edge.kind === "depends-on" ? 175 : edge.kind === "related" ? 220 : 135))
          .strength((edge) => (edge.kind === "depends-on" ? 0.45 : 0.2)),
      )
      .force("charge", forceManyBody<LayoutNode>().strength((node) => (node.kind === "concept" ? -850 : -360)))
      .force("collide", forceCollide<LayoutNode>().radius((node) => node.radius + 42).iterations(2))
      .force("center", forceCenter(WIDTH / 2, HEIGHT / 2))
      .force("x", forceX<LayoutNode>(WIDTH / 2).strength(0.025))
      .force("y", forceY<LayoutNode>(HEIGHT / 2).strength(0.04))
      .stop();
    simulationRef.current = simulation;
    const update = () => setLayout({ nodes: [...nodes], edges: [...edges] });
    if (reducedMotion) {
      for (let index = 0; index < 350; index += 1) simulation.tick();
      update();
    } else {
      simulation.on("tick", update);
      simulation.alpha(0.9).restart();
      update();
    }
    return () => {
      simulation.stop();
      simulationRef.current = null;
    };
  }, [visibleGraph, reducedMotion]);

  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const wheel = (event: WheelEvent) => {
      event.preventDefault();
      const point = svgPoint(svg, event.clientX, event.clientY);
      setView((current) => zoomAt(current, point, Math.exp(-event.deltaY * 0.0015)));
    };
    svg.addEventListener("wheel", wheel, { passive: false });
    return () => svg.removeEventListener("wheel", wheel);
  }, []);

  const requestedActive = hovered ?? focused;
  const activeNode = visibleGraph.nodes.find((node) => node.id === requestedActive) ?? null;
  const activeId = activeNode?.id ?? null;
  const highlight = useMemo(() => graphHighlight(visibleGraph, activeId), [visibleGraph, activeId]);
  const sectionCount = graph.nodes.filter((node) => node.kind === "section").length;

  const startDrag = (event: PointerEvent<SVGGElement>, node: LayoutNode) => {
    if (event.button !== 0) return;
    event.preventDefault();
    event.stopPropagation();
    const svg = svgRef.current;
    if (!svg) return;
    const point = svgPoint(svg, event.clientX, event.clientY);
    const world = { x: (point.x - viewRef.current.x) / viewRef.current.k, y: (point.y - viewRef.current.y) / viewRef.current.k };
    dragRef.current = {
      pointerId: event.pointerId,
      node,
      offset: { x: (node.x ?? 0) - world.x, y: (node.y ?? 0) - world.y },
      start: { x: event.clientX, y: event.clientY },
      moved: false,
    };
    svg.setPointerCapture(event.pointerId);
    node.fx = node.x;
    node.fy = node.y;
    if (!reducedMotion) simulationRef.current?.alphaTarget(0.18).restart();
  };

  const startPan = (event: PointerEvent<SVGSVGElement>) => {
    if (event.button !== 0 || dragRef.current) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    panRef.current = {
      pointerId: event.pointerId,
      start: { x: event.clientX, y: event.clientY },
      view: viewRef.current,
    };
  };

  const movePointer = (event: PointerEvent<SVGSVGElement>) => {
    const drag = dragRef.current;
    if (drag?.pointerId === event.pointerId) {
      const point = svgPoint(event.currentTarget, event.clientX, event.clientY);
      const world = { x: (point.x - viewRef.current.x) / viewRef.current.k, y: (point.y - viewRef.current.y) / viewRef.current.k };
      drag.node.fx = world.x + drag.offset.x;
      drag.node.fy = world.y + drag.offset.y;
      drag.node.x = drag.node.fx;
      drag.node.y = drag.node.fy;
      drag.moved ||= Math.hypot(event.clientX - drag.start.x, event.clientY - drag.start.y) > 3;
      setLayout((current) => ({ ...current, nodes: [...current.nodes] }));
      return;
    }
    const pan = panRef.current;
    if (pan?.pointerId === event.pointerId) {
      const bounds = event.currentTarget.getBoundingClientRect();
      const scale = WIDTH / bounds.width;
      setView({
        ...pan.view,
        x: pan.view.x + (event.clientX - pan.start.x) * scale,
        y: pan.view.y + (event.clientY - pan.start.y) * (HEIGHT / bounds.height),
      });
    }
  };

  const finishPointer = (event: PointerEvent<SVGSVGElement>) => {
    const drag = dragRef.current;
    if (drag?.pointerId === event.pointerId) {
      suppressClick.current = drag.moved;
      window.setTimeout(() => {
        suppressClick.current = false;
      }, 0);
      drag.node.fx = null;
      drag.node.fy = null;
      dragRef.current = null;
      simulationRef.current?.alphaTarget(0);
      if (reducedMotion) simulationRef.current?.stop();
    }
    if (panRef.current?.pointerId === event.pointerId) panRef.current = null;
  };

  const openWithKeyboard = (event: KeyboardEvent<SVGGElement>, node: LayoutNode) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      router.push(node.href);
    }
  };

  const resetView = () => setView({ x: 0, y: 0, k: 1 });
  const zoom = (factor: number) => setView((current) => zoomAt(current, { x: WIDTH / 2, y: HEIGHT / 2 }, factor));

  return (
    <div className="atlas-concept-map">
      <div className="atlas-map-toolbar">
        <button type="button" className="sb-key-button" aria-pressed={showBooks} onClick={() => setShowBooks((shown) => !shown)}>
          Book sections
        </button>
        <span className="atlas-map-zoom" aria-label="Map zoom">
          <button type="button" className="sb-key-button" onClick={() => zoom(1.25)} aria-label="Zoom in">+</button>
          <button type="button" className="sb-key-button" onClick={() => zoom(0.8)} aria-label="Zoom out">−</button>
          <button type="button" className="sb-key-button" onClick={resetView}>Reset view</button>
        </span>
      </div>
      <p id="atlas-map-instructions" className="atlas-map-instructions">
        Drag nodes to move them. Drag the background to pan and scroll to zoom. Focus a node and press Enter to open it.
      </p>
      {showBooks && sectionCount === 0 && <p className="atlas-map-notice">No book sections declare concepts yet.</p>}
      {visibleGraph.nodes.length ? (
        <svg
          ref={svgRef}
          className="atlas-map-canvas"
          viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
          role="group"
          aria-label="Interactive concept graph"
          aria-describedby="atlas-map-instructions"
          onPointerDown={startPan}
          onPointerMove={movePointer}
          onPointerUp={finishPointer}
          onPointerCancel={finishPointer}
        >
          <defs>
            <marker id="atlas-map-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse">
              <path d="M 0 0 L 8 4 L 0 8 z" className="atlas-map-arrow" />
            </marker>
          </defs>
          <g transform={`translate(${view.x} ${view.y}) scale(${view.k})`}>
            <g className="atlas-map-edges">
              {layout.edges.map((edge) => {
                const line = edgeGeometry(edge);
                if (!line) return null;
                const dim = activeId !== null && !highlight.edges.has(edge.id);
                return (
                  <line
                    key={edge.id}
                    {...line}
                    className="atlas-map-edge"
                    data-kind={edge.kind}
                    data-dim={dim || undefined}
                    markerEnd={edge.kind === "depends-on" ? "url(#atlas-map-arrow)" : undefined}
                  />
                );
              })}
            </g>
            <g className="atlas-map-nodes">
              {layout.nodes.map((node) => {
                const dim = activeId !== null && !highlight.nodes.has(node.id);
                return (
                  <g
                    key={node.id}
                    transform={`translate(${node.x ?? 0} ${node.y ?? 0})`}
                    className="atlas-map-node"
                    data-kind={node.kind}
                    data-root={node.root || undefined}
                    data-dim={dim || undefined}
                    data-active={activeId === node.id || undefined}
                    role="link"
                    tabIndex={0}
                    aria-label={`${node.kind === "section" ? "Book section" : node.root ? "Root concept" : "Concept"}: ${node.title}`}
                    onPointerDown={(event) => startDrag(event, node)}
                    onClick={(event) => {
                      if (suppressClick.current) {
                        event.preventDefault();
                        return;
                      }
                      router.push(node.href);
                    }}
                    onKeyDown={(event) => openWithKeyboard(event, node)}
                    onMouseEnter={() => setHovered(node.id)}
                    onMouseLeave={() => setHovered(null)}
                    onFocus={() => setFocused(node.id)}
                    onBlur={() => setFocused(null)}
                  >
                    <title>{node.summary || node.title}</title>
                    {node.kind === "section" ? (
                      <rect className="atlas-map-node-shape" x={-node.radius} y={-node.radius} width={node.radius * 2} height={node.radius * 2} />
                    ) : (
                      <>
                        {node.root && <circle className="atlas-map-root-ring" r={node.radius + 5} />}
                        <circle className="atlas-map-node-shape" r={node.radius} />
                      </>
                    )}
                    <text className="atlas-map-node-label" x={node.radius + 7} y={4}>
                      {node.kind === "section" && node.number ? `${node.number} ${node.title}` : node.title}
                    </text>
                  </g>
                );
              })}
            </g>
          </g>
        </svg>
      ) : (
        <p className="atlas-empty">There are no canonical concepts to map.</p>
      )}
      <div className="atlas-map-detail" aria-live="polite">
        {activeNode ? (
          <>
            <strong>{activeNode.title}</strong>
            <span>{activeNode.summary}</span>
            {activeNode.kind === "concept" && (
              <span>{activeNode.dependentCount} direct {activeNode.dependentCount === 1 ? "dependent concept" : "dependent concepts"}</span>
            )}
          </>
        ) : (
          <span>Hover or focus a concept to show its prerequisites and dependent concepts.</span>
        )}
      </div>
      <div className="atlas-map-legend" aria-label="Legend">
        <span className="atlas-map-legend-label">Nodes</span>
        <span><i className="atlas-map-legend-node" data-root="true" />Root</span>
        <span><i className="atlas-map-legend-node" />Concept</span>
        <span><i className="atlas-map-legend-node" data-section="true" />Section</span>
        <span className="atlas-map-legend-label">Concept links</span>
        <span><i className="atlas-map-legend-line" data-kind="depends-on" />Depends on</span>
        <span><i className="atlas-map-legend-line" data-kind="related" />Related</span>
        <span><i className="atlas-map-legend-line" data-kind="broader" />Broader</span>
        {showBooks && (
          <>
            <span className="atlas-map-legend-label">Section roles</span>
            {TREATMENT_ROLES.map((role) => (
              <span key={role}><i className="atlas-map-legend-line" data-kind={role} />{ROLE_NAMES[role]}</span>
            ))}
          </>
        )}
      </div>
      <details className="atlas-map-index">
        <summary>Node links</summary>
        <ul>
          {visibleGraph.nodes.map((node) => (
            <li key={node.id}><a href={node.href}>{node.kind === "section" && node.number ? `${node.number} ` : ""}{node.title}</a></li>
          ))}
        </ul>
      </details>
    </div>
  );
}
