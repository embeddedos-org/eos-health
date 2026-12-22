/*
 * Renders a page under the node test environment, without a DOM: React runs
 * through react-dom/server, and useState / useRef / useEffect are replaced by
 * versions a test can drive. A test calls render(), invokes a recorded
 * element's handler, and renders again to see the new state.
 *
 * State is matched to hooks by call order, so a test must keep the same
 * components mounted between renders. Effects never run by themselves;
 * they are listed in `effects` for a test to call.
 */
import { createRequire } from "node:module";
import { renderToStaticMarkup } from "react-dom/server";
import { Router } from "wouter";

// The real React, also when the test mocks "react" with reactMock below.
const React: typeof import("react") = createRequire(import.meta.url)("react");

type Props = Record<string, any>;

let slots: any[] = [];
let cursor = 0;

export const harness = {
  /** The URL the page is rendered at. */
  path: "/app",
  /** Query results by procedure path, e.g. "devices.list". */
  data: {} as Record<string, unknown>,
  /** What useSimulation() returns, for tests that mock the hook. */
  sim: {} as Props,
  /** Options passed to useMutation, by procedure path. */
  mutations: {} as Record<string, Props>,
  /** The same options in registration order, when several components use one procedure. */
  registered: [] as Array<[string, Props]>,
  /** Every mutate / mutateAsync call: [path, input, options]. */
  calls: [] as Array<[string, any, any?]>,
  /** Set to make mutateAsync reject. */
  mutationError: null as Error | null,
  /** Paths that were refetched or invalidated. */
  refreshed: [] as string[],
  effects: [] as Array<() => void | (() => void)>,
  elements: [] as Array<{ type: any; props: Props }>,

  reset() {
    slots = [];
    Object.assign(harness, {
      path: "/app",
      data: {}, mutations: {}, registered: [], calls: [], mutationError: null, refreshed: [], effects: [], elements: [],
      sim: {
        connected: true, health: null, ecgBuffer: [], status: null, breathResult: null, anomalyLog: [],
        triggerBreathTest() {}, setTENS() {}, setDevice() {},
      },
    });
  },

  render(component: import("react").ComponentType<any>, props: Props = {}): string {
    cursor = 0;
    harness.effects = [];
    harness.registered = [];
    harness.elements = [];
    return renderToStaticMarkup(
      React.createElement(Router, { ssrPath: harness.path, children: React.createElement(component, props) }),
    );
  },

  /** Elements of the last render whose text children include `text`. */
  withText(type: any, text: string) {
    return harness.elements.filter((e) => e.type === type && textOf(e.props.children).includes(text));
  },
};

function textOf(node: any): string {
  if (Array.isArray(node)) return node.map(textOf).join("");
  if (typeof node === "string" || typeof node === "number") return String(node);
  return node?.props ? textOf(node.props.children) : "";
}

function slot<T>(init: () => T): { value: T } {
  const i = cursor++;
  return (slots[i] ??= { value: init() });
}

/** Factory result for vi.mock("react"). */
export const reactMock = {
  default: React,
  ...React,
  useState(init: any) {
    const s = slot(() => (typeof init === "function" ? init() : init));
    return [s.value, (next: any) => { s.value = typeof next === "function" ? next(s.value) : next; }];
  },
  useRef(init: any) {
    return slot(() => ({ current: init })).value;
  },
  useEffect(fn: () => void | (() => void)) {
    harness.effects.push(fn);
  },
};

// The project's tsconfig keeps JSX for Vite, so under Vitest it compiles to
// React.createElement on a global React.
(globalThis as any).React = {
  ...React,
  createElement(type: any, props: any, ...children: any[]) {
    const element = (React.createElement as any)(type, props, ...children);
    harness.elements.push({ type, props: element.props });
    return element;
  },
};

function procedure(path: string[]): any {
  const name = path.join(".");
  return new Proxy(() => {}, {
    get(_target, key: string) {
      const refresh = async () => { harness.refreshed.push(name); };
      switch (key) {
        case "useUtils":
          return () => procedure([]);
        case "useQuery":
          return () => ({ data: harness.data[name], isLoading: false, refetch: refresh });
        case "invalidate":
          return refresh;
        case "useMutation":
          return (options: Props = {}) => {
            harness.mutations[name] = options;
            harness.registered.push([name, options]);
            return {
              isPending: false,
              mutate: (input: any, callOptions?: any) => { harness.calls.push([name, input, callOptions]); },
              mutateAsync: async (input: any) => {
                harness.calls.push([name, input]);
                if (harness.mutationError) {
                  options.onError?.(harness.mutationError);
                  throw harness.mutationError;
                }
                options.onSuccess?.({ success: true });
              },
            };
          };
        default:
          return procedure([...path, key]);
      }
    },
  });
}

/** Stand-in for the tRPC client exported by @/lib/trpc. */
export const trpcMock = procedure([]);

harness.reset();
