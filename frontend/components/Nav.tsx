"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { clearSession, getEmail } from "@/lib/api";

export default function Nav() {
  const pathname = usePathname();
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);

  useEffect(() => {
    setEmail(getEmail());
  }, [pathname]);

  const links = [
    { href: "/", label: "Overview" },
    { href: "/chat", label: "Workspace" },
    { href: "/eval", label: "Evaluation" },
  ];

  return (
    <header className="border-b hairline bg-paper">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link href="/" className="flex items-baseline gap-2">
          <span className="font-display text-lg font-semibold tracking-tight text-ink">
            Options Research Copilot
          </span>
          <span className="section-label hidden sm:inline">Research desk</span>
        </Link>
        <nav className="flex items-center gap-6 text-sm">
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className={
                pathname === l.href
                  ? "font-medium text-accent"
                  : "text-ink-secondary hover:text-ink"
              }
            >
              {l.label}
            </Link>
          ))}
          {email ? (
            <button
              onClick={() => {
                clearSession();
                setEmail(null);
                router.push("/");
              }}
              className="rounded-lg border hairline bg-white px-3 py-1.5 text-ink-secondary shadow-sm hover:text-ink"
              title={email}
            >
              Sign out
            </button>
          ) : (
            <Link
              href="/login"
              className="rounded-lg bg-accent px-3.5 py-1.5 font-medium text-white shadow-sm hover:bg-accent-hover"
            >
              Sign in
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
