/**
 * The two product links at the bottom of the Products page.
 *
 * There is no DOM in this test setup, so the page is called as a plain
 * function, with small stand-ins for React's hooks and for the router. The
 * state is kept between renders, as it is on the page: the router does not
 * remount it when only the device in the address changes.
 */
import * as React from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  state: [] as unknown[],
  cursor: 0,
  deps: undefined as unknown[] | undefined,
  effect: undefined as (() => void) | undefined,
  params: {} as { device?: string },
}));

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
  useState: (initial: unknown) => {
    const i = h.cursor++;
    if (!(i in h.state)) h.state[i] = initial;
    return [h.state[i], (next: unknown) => { h.state[i] = next; }];
  },
  useEffect: (effect: () => void, deps: unknown[]) => {
    if (!h.deps || deps.some((d, i) => d !== h.deps![i])) h.effect = effect;
    h.deps = deps;
  },
}));
vi.mock("wouter", () => ({ Link: "a", useParams: () => h.params }));

import ProductInfo from "../client/src/pages/ProductInfo";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

type Node = { type: any; props: any };

/** All elements of a rendered tree, outermost first. */
function elements(node: any): Node[] {
  if (Array.isArray(node)) return node.flatMap(elements);
  if (!node || typeof node !== "object" || !node.props) return [];
  return [node, ...elements(node.props.children)];
}

function render(): Node[] {
  h.cursor = 0;
  h.effect = undefined;
  const page = elements(ProductInfo());
  if (!h.effect) return page;
  (h.effect as () => void)();
  return render();
}

/** The name in the heading of the product being shown. */
const shown = () => render().find(e => e.type === "h2")!.props.children;

const open = (device: string) => {
  h.params = { device };
};
const pressLink = (device: string) => {
  const link = render().find(e => e.type === "a" && e.props.href === `/app/products/${device}`)!;
  link.props.onClick?.();
  open(device);
};
const pressCard = (name: string) => {
  render().find(e => e.props.product?.name === name)!.props.onClick();
};

describe("Products page", () => {
  beforeEach(() => {
    h.state = [];
    h.deps = undefined;
    open("health-key-ultra");
  });

  it("shows the device in the address", () => {
    expect(shown()).toBe("HEALTH-KEY ULTRA");
  });

  it("shows the other product when its link is pressed", () => {
    pressLink("health-band-neuro");
    expect(shown()).toBe("HEALTH-BAND Neuro");
  });

  it("follows the browser's Back button", () => {
    pressLink("health-band-neuro");
    expect(shown()).toBe("HEALTH-BAND Neuro");
    open("health-key-ultra");
    expect(shown()).toBe("HEALTH-KEY ULTRA");
  });

  it("returns to the device in the address after the other card was picked", () => {
    pressCard("HEALTH-BAND Neuro");
    expect(shown()).toBe("HEALTH-BAND Neuro");
    pressLink("health-key-ultra");
    expect(shown()).toBe("HEALTH-KEY ULTRA");
  });
});
