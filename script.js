import React, { Component, Suspense, lazy, useEffect, useMemo, useState } from "https://esm.sh/react@18.3.1";
import { createRoot } from "https://esm.sh/react-dom@18.3.1/client?deps=react@18.3.1";
import { AnimatePresence, motion } from "https://esm.sh/framer-motion@11.18.2?deps=react@18.3.1,react-dom@18.3.1";
import gsap from "https://esm.sh/gsap@3.12.5";
import { ScrollTrigger } from "https://esm.sh/gsap@3.12.5/ScrollTrigger";
import {
  ArrowRight,
  Bot,
  Check,
  ChevronRight,
  Command,
  Globe2,
  Layers3,
  LockKeyhole,
  Menu,
  Moon,
  Play,
  ShieldCheck,
  Sparkles,
  Sun,
  Workflow,
  X,
  Zap,
} from "https://esm.sh/lucide-react@0.468.0?deps=react@18.3.1";

gsap.registerPlugin(ScrollTrigger);

const h = React.createElement;
const cx = (...classes) => classes.filter(Boolean).join(" ");

const navItems = ["Platform", "Solutions", "Security", "Pricing", "Contact"];

const metrics = [
  ["2.1B", "workflow events orchestrated monthly"],
  ["99.99%", "control-plane availability"],
  ["41%", "average support workload reduction"],
];

const features = [
  [Workflow, "Adaptive orchestration", "Route work across models, people, and tools with policy-aware decisions in real time."],
  [ShieldCheck, "Governance by default", "SOC-ready audit trails, approval gates, PII redaction, and granular permissions."],
  [Layers3, "Revenue intelligence", "Unify GTM signals, product telemetry, and finance data into predictive operating views."],
  [Zap, "Sub-second actions", "Edge-cached automations and streaming updates keep every operator in flow."],
];

const workflowSteps = [
  "Detect anomalous enterprise renewal risk",
  "Summarize open product, support, and billing signals",
  "Draft an account plan for RevOps approval",
  "Trigger compliant Slack, CRM, and warehouse updates",
];

const plans = [
  ["Launch", "$49", "For teams proving AI operations", ["10k automation runs", "5 seats", "Core workflow templates"]],
  ["Scale", "$249", "For departments standardizing work", ["250k automation runs", "SSO and SCIM", "Advanced approvals"]],
  ["Enterprise", "Custom", "For regulated global companies", ["Dedicated control plane", "Custom retention", "24/7 success engineering"]],
];

const imageUrls = [
  "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?auto=format&fit=crop&w=900&q=80",
  "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=900&q=80",
  "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=900&q=80",
];

function IconButton({ children, label, className, ...props }) {
  return h(
    "button",
    {
      className: cx("focus-ring inline-flex h-11 w-11 items-center justify-center rounded-full border border-black/10 bg-white/70 text-ink shadow-sm transition hover:-translate-y-0.5 hover:bg-white dark:border-white/10 dark:bg-white/10 dark:text-white", className),
      "aria-label": label,
      ...props,
    },
    children,
  );
}

function Button({ children, variant = "primary", className = "", ...props }) {
  const styles = variant === "primary"
    ? "bg-ink text-white shadow-glow hover:bg-black dark:bg-white dark:text-ink"
    : "border border-black/10 bg-white/70 text-ink hover:bg-white dark:border-white/10 dark:bg-white/10 dark:text-white dark:hover:bg-white/15";

  return h(
    "button",
    {
      className: cx("focus-ring group inline-flex items-center justify-center gap-2 rounded-full px-5 py-3 text-sm font-bold transition duration-300 hover:-translate-y-0.5", styles, className),
      ...props,
    },
    children,
  );
}

function ThemeToggle() {
  const [dark, setDark] = useState(() => localStorage.getItem("theme") === "dark" || (!localStorage.getItem("theme") && matchMedia("(prefers-color-scheme: dark)").matches));

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);

  return h(IconButton, { label: "Toggle dark mode", onClick: () => setDark((value) => !value) }, dark ? h(Sun, { size: 18 }) : h(Moon, { size: 18 }));
}

function Navbar() {
  const [open, setOpen] = useState(false);

  return h(
    "header",
    { className: "fixed inset-x-0 top-0 z-50 px-4 pt-4 sm:px-6" },
    h(
      "nav",
      { className: "glass mx-auto flex max-w-7xl items-center justify-between rounded-full px-3 py-2", "aria-label": "Main navigation" },
      h("a", { href: "#main", className: "focus-ring flex items-center gap-2 rounded-full px-2 font-display text-lg font-extrabold tracking-tight" },
        h("span", { className: "grid h-9 w-9 place-items-center rounded-full bg-ink text-cyanx dark:bg-white dark:text-ink" }, h(Command, { size: 18 })),
        "AstraGrid",
      ),
      h("div", { className: "hidden items-center gap-1 lg:flex" }, navItems.map((item) => h("a", { key: item, href: `#${item.toLowerCase()}`, className: "focus-ring rounded-full px-4 py-2 text-sm font-semibold text-black/65 transition hover:bg-black/5 hover:text-ink dark:text-white/70 dark:hover:bg-white/10 dark:hover:text-white" }, item))),
      h("div", { className: "flex items-center gap-2" },
        h(ThemeToggle),
        h("a", { href: "#contact", className: "focus-ring hidden rounded-full bg-ink px-4 py-2 text-sm font-bold text-white transition hover:-translate-y-0.5 dark:bg-white dark:text-ink sm:inline-flex" }, "Book demo"),
        h(IconButton, { label: open ? "Close menu" : "Open menu", className: "lg:hidden", onClick: () => setOpen(!open) }, open ? h(X, { size: 19 }) : h(Menu, { size: 19 })),
      ),
    ),
    h(AnimatePresence, null, open && h(motion.div, {
      initial: { opacity: 0, y: -12, scale: 0.98 },
      animate: { opacity: 1, y: 0, scale: 1 },
      exit: { opacity: 0, y: -12, scale: 0.98 },
      className: "glass mx-4 mt-3 rounded-3xl p-3 lg:hidden",
    }, navItems.map((item) => h("a", { key: item, href: `#${item.toLowerCase()}`, onClick: () => setOpen(false), className: "focus-ring block rounded-2xl px-4 py-3 font-semibold text-black/70 hover:bg-black/5 dark:text-white/75 dark:hover:bg-white/10" }, item))))
  );
}

function Hero() {
  useEffect(() => {
    const ctx = gsap.context(() => {
      gsap.from(".hero-animate", { y: 34, opacity: 0, duration: 1, stagger: 0.12, ease: "power3.out" });
      gsap.to(".hero-orb", { y: 28, x: -24, duration: 5, repeat: -1, yoyo: true, ease: "sine.inOut" });
    });
    return () => ctx.revert();
  }, []);

  return h(
    "section",
    { id: "main", className: "relative isolate min-h-screen overflow-hidden px-4 pb-16 pt-32 sm:px-6 lg:pt-40" },
    h("div", { className: "animated-orb hero-orb -left-40 top-16" }),
    h("div", { className: "animated-orb bottom-0 right-[-18rem] opacity-30" }),
    h("div", { className: "mx-auto grid max-w-7xl items-center gap-10 lg:grid-cols-[1.02fr_.98fr]" },
      h("div", null,
        h("div", { className: "hero-animate glass mb-6 inline-flex items-center gap-2 rounded-full px-3 py-2 text-sm font-bold text-black/70 dark:text-white/75" }, h(Sparkles, { size: 16, className: "text-violetx" }), "2026 AI operating system for modern teams"),
        h("h1", { className: "hero-animate max-w-4xl font-display text-5xl font-extrabold leading-[0.94] tracking-[-0.06em] sm:text-7xl lg:text-8xl" }, "Run AI workflows with ", h("span", { className: "gradient-text" }, "boardroom-grade control"), "."),
        h("p", { className: "hero-animate mt-6 max-w-2xl text-lg leading-8 text-black/66 dark:text-white/68 sm:text-xl" }, "AstraGrid turns fragmented automations into a governed command center for revenue, support, finance, and product teams."),
        h("div", { className: "hero-animate mt-8 flex flex-col gap-3 sm:flex-row" },
          h(Button, { onClick: () => document.querySelector("#contact").scrollIntoView({ behavior: "smooth" }) }, "Start pilot", h(ArrowRight, { size: 17, className: "transition group-hover:translate-x-1" })),
          h(Button, { variant: "secondary", onClick: () => document.querySelector("#platform").scrollIntoView({ behavior: "smooth" }) }, h(Play, { size: 16 }), "Watch overview"),
        ),
        h("dl", { className: "hero-animate mt-10 grid gap-3 sm:grid-cols-3" }, metrics.map(([value, label]) => h("div", { key: value, className: "glass rounded-3xl p-4" }, h("dt", { className: "font-display text-2xl font-extrabold" }, value), h("dd", { className: "mt-1 text-sm text-black/58 dark:text-white/60" }, label))))
      ),
      h(DashboardPreview),
    ),
  );
}

function DashboardPreview() {
  return h("div", { className: "hero-animate mesh-card glass-strong relative overflow-hidden rounded-[2rem] p-4 sm:p-5" },
    h("div", { className: "mb-4 flex items-center justify-between" },
      h("div", null, h("p", { className: "text-sm font-bold text-black/50 dark:text-white/54" }, "Live Operations"), h("h2", { className: "font-display text-2xl font-extrabold" }, "Renewal Risk Command")),
      h("span", { className: "rounded-full bg-emerald-400/20 px-3 py-1 text-xs font-bold text-emerald-600 dark:text-emerald-300" }, "Healthy"),
    ),
    h("div", { className: "grid gap-3 sm:grid-cols-2" },
      h("div", { className: "rounded-3xl bg-ink p-5 text-white dark:bg-white dark:text-ink" }, h("p", { className: "text-sm opacity-60" }, "Revenue protected"), h("p", { className: "mt-2 font-display text-4xl font-extrabold" }, "$4.8M"), h("div", { className: "mt-5 h-2 rounded-full bg-white/15 dark:bg-black/10" }, h("div", { className: "h-full w-4/5 rounded-full bg-cyanx" }))),
      h("div", { className: "rounded-3xl border border-black/10 bg-white/55 p-5 dark:border-white/10 dark:bg-white/5" }, h("p", { className: "text-sm text-black/55 dark:text-white/60" }, "Policy confidence"), h("p", { className: "mt-2 font-display text-4xl font-extrabold" }, "98%"), h("p", { className: "mt-4 text-sm text-black/55 dark:text-white/60" }, "3 approvals routed automatically")),
    ),
    h("div", { className: "mt-3 space-y-3" }, workflowSteps.map((step, index) => h("div", { key: step, className: "flex items-center gap-3 rounded-2xl border border-black/10 bg-white/60 p-3 dark:border-white/10 dark:bg-white/5" }, h("span", { className: "grid h-8 w-8 shrink-0 place-items-center rounded-full bg-cyanx text-sm font-black text-ink" }, index + 1), h("span", { className: "text-sm font-semibold text-black/70 dark:text-white/75" }, step))))
  );
}

function SectionHeading({ eyebrow, title, text }) {
  return h("div", { className: "reveal mx-auto mb-12 max-w-3xl text-center" },
    h("p", { className: "mb-3 text-sm font-extrabold uppercase tracking-[0.22em] text-violetx" }, eyebrow),
    h("h2", { className: "font-display text-4xl font-extrabold tracking-[-0.04em] sm:text-6xl" }, title),
    h("p", { className: "mx-auto mt-5 max-w-2xl text-lg leading-8 text-black/62 dark:text-white/64" }, text),
  );
}

function Platform() {
  return h("section", { id: "platform", className: "px-4 py-20 sm:px-6" },
    h("div", { className: "mx-auto max-w-7xl" },
      h(SectionHeading, { eyebrow: "Platform", title: "Every workflow gets a command layer.", text: "AstraGrid combines orchestration, observability, policy, and human review into composable primitives your operators can trust." }),
      h("div", { className: "grid gap-4 md:grid-cols-2 lg:grid-cols-4" }, features.map(([Icon, title, text]) => h("article", { key: title, className: "reveal glass rounded-[2rem] p-6 transition duration-300 hover:-translate-y-1" }, h("div", { className: "mb-5 grid h-12 w-12 place-items-center rounded-2xl bg-ink text-cyanx dark:bg-white dark:text-ink" }, h(Icon, { size: 22 })), h("h3", { className: "font-display text-xl font-extrabold" }, title), h("p", { className: "mt-3 text-sm leading-6 text-black/60 dark:text-white/62" }, text))))
    )
  );
}

function LazyImage({ src, alt }) {
  const [loaded, setLoaded] = useState(false);
  return h("div", { className: cx("relative aspect-[4/3] overflow-hidden rounded-[2rem]", !loaded && "skeleton") },
    h("img", { src, alt, loading: "lazy", decoding: "async", width: "900", height: "675", onLoad: () => setLoaded(true), className: cx("h-full w-full object-cover transition duration-700", loaded ? "opacity-100 scale-100" : "opacity-0 scale-105") }),
  );
}

function Solutions() {
  const items = ["RevOps predicts churn before dashboards update", "Support resolves escalations with source-linked context", "Finance automates close checks without losing approvals"];
  return h("section", { id: "solutions", className: "px-4 py-20 sm:px-6" },
    h("div", { className: "mx-auto grid max-w-7xl items-center gap-8 lg:grid-cols-[.9fr_1.1fr]" },
      h("div", { className: "reveal" },
        h("p", { className: "mb-3 text-sm font-extrabold uppercase tracking-[0.22em] text-violetx" }, "Solutions"),
        h("h2", { className: "font-display text-4xl font-extrabold tracking-[-0.04em] sm:text-6xl" }, "Designed for high-stakes operating rhythms."),
        h("p", { className: "mt-5 text-lg leading-8 text-black/62 dark:text-white/64" }, "Replace brittle scripts and scattered AI prompts with secure workflows that feel native to every team."),
        h("div", { className: "mt-8 space-y-3" }, items.map((item) => h("div", { key: item, className: "glass flex items-center gap-3 rounded-2xl p-4" }, h(Check, { size: 18, className: "text-emerald-500" }), h("span", { className: "font-semibold text-black/72 dark:text-white/76" }, item))))
      ),
      h("div", { className: "grid gap-4 sm:grid-cols-3 lg:gap-5" }, imageUrls.map((src, index) => h("div", { key: src, className: cx("reveal", index === 1 && "sm:mt-10", index === 2 && "sm:mt-20") }, h(LazyImage, { src, alt: ["Secure server infrastructure", "Global operating network", "Analytics dashboard workstation"][index] }))))
    )
  );
}

function Security() {
  return h("section", { id: "security", className: "px-4 py-20 sm:px-6" },
    h("div", { className: "glass-strong mx-auto max-w-7xl overflow-hidden rounded-[2.4rem] p-6 sm:p-10" },
      h("div", { className: "grid gap-8 lg:grid-cols-[1fr_.9fr]" },
        h("div", { className: "reveal" }, h("div", { className: "mb-5 grid h-14 w-14 place-items-center rounded-2xl bg-cyanx text-ink" }, h(LockKeyhole, { size: 24 })), h("h2", { className: "font-display text-4xl font-extrabold tracking-[-0.04em] sm:text-6xl" }, "Security that operators notice only when they need it."), h("p", { className: "mt-5 text-lg leading-8 text-black/62 dark:text-white/64" }, "Data boundaries, deterministic auditability, encryption, model controls, and human review are first-class product surfaces.")),
        h("div", { className: "reveal grid gap-3" }, ["SOC 2 Type II aligned controls", "Bring-your-own-model routing", "Regional data residency", "End-to-end audit exports", "Role-based workflow approvals"].map((item) => h("div", { key: item, className: "rounded-2xl border border-black/10 bg-white/50 p-4 font-bold dark:border-white/10 dark:bg-white/5" }, item)))
      )
    )
  );
}

function Pricing() {
  return h("section", { id: "pricing", className: "px-4 py-20 sm:px-6" },
    h("div", { className: "mx-auto max-w-7xl" },
      h(SectionHeading, { eyebrow: "Pricing", title: "Start lean. Scale without replatforming.", text: "Transparent plans for teams adopting AI operations, with enterprise controls when your workflows become mission-critical." }),
      h("div", { className: "grid gap-4 lg:grid-cols-3" }, plans.map(([name, price, desc, perks], index) => h("article", { key: name, className: cx("reveal rounded-[2rem] p-6", index === 1 ? "bg-ink text-white shadow-glow dark:bg-white dark:text-ink" : "glass") }, h("h3", { className: "font-display text-2xl font-extrabold" }, name), h("p", { className: cx("mt-2 text-sm", index === 1 ? "text-white/66 dark:text-black/60" : "text-black/60 dark:text-white/62") }, desc), h("p", { className: "mt-6 font-display text-5xl font-extrabold tracking-[-0.05em]" }, price), h("ul", { className: "mt-6 space-y-3" }, perks.map((perk) => h("li", { key: perk, className: "flex items-center gap-3 text-sm font-semibold" }, h(Check, { size: 17, className: index === 1 ? "text-cyanx dark:text-violetx" : "text-emerald-500" }), perk))), h(Button, { variant: index === 1 ? "secondary" : "primary", className: "mt-7 w-full" }, "Choose plan", h(ChevronRight, { size: 17 })))) )
    )
  );
}

function Contact() {
  const [sent, setSent] = useState(false);
  const fields = useMemo(() => [
    ["name", "Name", "text", "Maya Chen"],
    ["email", "Work email", "email", "maya@company.com"],
    ["company", "Company", "text", "Northstar Labs"],
  ], []);

  return h("section", { id: "contact", className: "px-4 py-20 sm:px-6" },
    h("div", { className: "mx-auto grid max-w-7xl gap-8 lg:grid-cols-[.9fr_1.1fr]" },
      h("div", { className: "reveal" }, h("p", { className: "mb-3 text-sm font-extrabold uppercase tracking-[0.22em] text-violetx" }, "Contact"), h("h2", { className: "font-display text-4xl font-extrabold tracking-[-0.04em] sm:text-6xl" }, "Build your first governed workflow this week."), h("p", { className: "mt-5 text-lg leading-8 text-black/62 dark:text-white/64" }, "Tell us where your teams lose time. We will map the first automation, controls, and success metrics before the pilot starts."), h("div", { className: "mt-8 flex items-center gap-3 text-sm font-bold text-black/64 dark:text-white/64" }, h(Globe2, { size: 18 }), "San Francisco / London / Bengaluru / Remote")),
      h("form", { className: "reveal glass-strong rounded-[2rem] p-5 sm:p-7", onSubmit: (event) => { event.preventDefault(); setSent(true); }, "aria-label": "Contact form" },
        fields.map(([id, label, type, placeholder]) => h("label", { key: id, className: "mb-4 block" }, h("span", { className: "mb-2 block text-sm font-bold" }, label), h("input", { required: true, id, name: id, type, placeholder, className: "focus-ring w-full rounded-2xl border border-black/10 bg-white/70 px-4 py-3 outline-none transition dark:border-white/10 dark:bg-white/10" }))),
        h("label", { className: "mb-5 block" }, h("span", { className: "mb-2 block text-sm font-bold" }, "What should AI automate first?"), h("textarea", { required: true, name: "message", rows: 5, placeholder: "Describe a workflow, handoff, or reporting loop...", className: "focus-ring w-full resize-none rounded-2xl border border-black/10 bg-white/70 px-4 py-3 outline-none transition dark:border-white/10 dark:bg-white/10" })),
        h(Button, { className: "w-full", type: "submit" }, sent ? "Request received" : "Request pilot", h(ArrowRight, { size: 17 })),
        h("p", { className: "mt-4 text-center text-xs text-black/54 dark:text-white/56", role: sent ? "status" : undefined }, sent ? "A solution engineer will reply within one business day." : "No spam. Your data is used only to respond to this request."),
      )
    )
  );
}

function Footer() {
  return h("footer", { className: "px-4 pb-10 pt-12 sm:px-6" },
    h("div", { className: "glass mx-auto flex max-w-7xl flex-col gap-5 rounded-[2rem] p-6 sm:flex-row sm:items-center sm:justify-between" },
      h("div", null, h("div", { className: "flex items-center gap-2 font-display text-xl font-extrabold" }, h("span", { className: "grid h-9 w-9 place-items-center rounded-full bg-ink text-cyanx dark:bg-white dark:text-ink" }, h(Command, { size: 18 })), "AstraGrid"), h("p", { className: "mt-2 text-sm text-black/58 dark:text-white/60" }, `${new Date().getFullYear()} AstraGrid Systems. Built for reliable AI operations.`)),
      h("div", { className: "flex flex-wrap gap-3 text-sm font-bold text-black/58 dark:text-white/60" }, [["Platform", "#platform"], ["Security", "#security"], ["Pricing", "#pricing"], ["Contact", "#contact"]].map(([item, href]) => h("a", { key: item, href, className: "focus-ring rounded-full px-3 py-2 hover:bg-black/5 dark:hover:bg-white/10" }, item)))
    )
  );
}

function Loader() {
  return h("div", { className: "mx-auto my-24 max-w-7xl px-4" }, h("div", { className: "skeleton h-64 rounded-[2rem]" }));
}

const LazySolutions = lazy(() => Promise.resolve({ default: Solutions }));
const LazySecurity = lazy(() => Promise.resolve({ default: Security }));
const LazyPricing = lazy(() => Promise.resolve({ default: Pricing }));
const LazyContact = lazy(() => Promise.resolve({ default: Contact }));

class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }
  static getDerivedStateFromError() { return { hasError: true }; }
  render() {
    if (this.state.hasError) {
      return h("main", { className: "grid min-h-screen place-items-center px-6 text-center" }, h("div", { className: "glass max-w-lg rounded-[2rem] p-8" }, h(Bot, { className: "mx-auto mb-4 text-violetx", size: 40 }), h("h1", { className: "font-display text-3xl font-extrabold" }, "Something went wrong"), h("p", { className: "mt-3 text-black/60 dark:text-white/62" }, "Refresh the page or contact support if the issue continues.")));
    }
    return this.props.children;
  }
}

function App() {
  useEffect(() => {
    document.body.classList.add("noise");
    const ctx = gsap.context(() => {
      gsap.utils.toArray(".reveal").forEach((el) => {
        gsap.fromTo(el, { y: 36, opacity: 0 }, { y: 0, opacity: 1, duration: 0.9, ease: "power3.out", scrollTrigger: { trigger: el, start: "top 84%" } });
      });
    });
    return () => ctx.revert();
  }, []);

  return h(ErrorBoundary, null,
    h(Navbar),
    h(AnimatePresence, { mode: "wait" },
      h(motion.main, { initial: { opacity: 0, y: 12 }, animate: { opacity: 1, y: 0 }, exit: { opacity: 0, y: -12 }, transition: { duration: 0.45, ease: [0.22, 1, 0.36, 1] } },
        h(Hero),
        h(Platform),
        h(Suspense, { fallback: h(Loader) }, h(LazySolutions), h(LazySecurity), h(LazyPricing), h(LazyContact)),
      )
    ),
    h(Footer),
  );
}

createRoot(document.getElementById("root")).render(h(App));
