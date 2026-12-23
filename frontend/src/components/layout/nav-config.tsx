import type { LucideIcon } from "lucide-react";
import { BookOpen, ClipboardCheck, Compass, LayoutDashboard, Scale, Settings } from "lucide-react";

export const navItems = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/study", label: "Lernen", icon: BookOpen },
  { href: "/exams", label: "Prüfung", icon: ClipboardCheck },
  { href: "/navigation", label: "Navigation", icon: Compass },
  { href: "/settings", label: "Settings", icon: Settings },
  { href: "/legal", label: "Rechtliches", icon: Scale },
] as const satisfies readonly {
  href: string;
  label: string;
  icon: LucideIcon;
}[];
