/**
 * The links in the top bar and the footer of the landing page.
 *
 * There is no DOM in this test setup, so the page is called as a plain
 * function, with small stand-ins for React's hooks, the router and the login.
 */
import * as React from "react";
import { describe, expect, it, vi } from "vitest";

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
  useState: (initial: unknown) => [initial, () => {}],
  useEffect: () => {},
  useRef: () => ({ current: null }),
}));
vi.mock("wouter", () => ({ Link: "a" }));
vi.mock("@/_core/hooks/useAuth", () => ({
  useAuth: () => ({ user: null, isAuthenticated: false }),
}));
vi.mock("@/const", () => ({ getLoginUrl: () => "https://login.example/" }));

import Home from "../client/src/pages/Home";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

type Node = { type: any; props: any };

/** All elements of a rendered tree, outermost first. */
function elements(node: any): Node[] {
  if (Array.isArray(node)) return node.flatMap(elements);
  if (!node || typeof node !== "object" || !node.props) return [];
  return [node, ...elements(node.props.children)];
}

const page = elements(Home());

/** Label and target of every link inside the first element of this type. */
const linksIn = (type: string) =>
  elements(page.find(e => e.type === type))
    .filter(e => e.type === "a")
    .map(e => ({ label: String(e.props.children), href: e.props.href as string }));

const REPO = "https://github.com/embeddedos-org/eos-health";

describe("Landing page links", () => {
  it("points every #link at a section that is on the page", () => {
    const ids = page.map(e => e.props.id).filter(Boolean);
    const broken = page
      .filter(e => e.type === "a" && e.props.href.startsWith("#"))
      .filter(e => !ids.includes(e.props.href.slice(1)))
      .map(e => `${e.props.children} -> ${e.props.href}`);
    expect(broken).toEqual([]);
  });

  it("keeps Products and Compare on the page", () => {
    expect(linksIn("nav")).toEqual(
      expect.arrayContaining([
        { label: "Products", href: "#products" },
        { label: "Compare", href: "#compare" },
      ])
    );
  });

  it("opens the patent list and the papers from the top bar", () => {
    expect(linksIn("nav")).toEqual(
      expect.arrayContaining([
        { label: "Patents", href: `${REPO}#patent-portfolio` },
        { label: "Research", href: `${REPO}/tree/main/academic` },
      ])
    );
  });

  it("gives every footer link a target", () => {
    expect(linksIn("footer")).toEqual([
      { label: "GitHub", href: REPO },
      { label: "Research", href: `${REPO}/tree/main/academic` },
      { label: "Patents", href: `${REPO}#patent-portfolio` },
      { label: "Contact", href: `${REPO}/issues` },
    ]);
  });
});
