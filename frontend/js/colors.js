export const COURSE_COLORS = {
  gray:    { swatch: "bg-neutral-500", border: "border-l-neutral-500", dot: "bg-neutral-500" },
  red:     { swatch: "bg-red-500",     border: "border-l-red-500",     dot: "bg-red-500" },
  amber:   { swatch: "bg-amber-500",   border: "border-l-amber-500",   dot: "bg-amber-500" },
  emerald: { swatch: "bg-emerald-500", border: "border-l-emerald-500", dot: "bg-emerald-500" },
  cyan:    { swatch: "bg-cyan-500",    border: "border-l-cyan-500",    dot: "bg-cyan-500" },
  blue:    { swatch: "bg-blue-500",    border: "border-l-blue-500",    dot: "bg-blue-500" },
  violet:  { swatch: "bg-violet-500",  border: "border-l-violet-500",  dot: "bg-violet-500" },
  pink:    { swatch: "bg-pink-500",    border: "border-l-pink-500",    dot: "bg-pink-500" },
};

export function getDotClass(colorName) {
  return COURSE_COLORS[colorName]?.dot || "bg-neutral-600";
}

export function getBorderClass(colorName) {
  return COURSE_COLORS[colorName]?.border || "border-l-transparent";
}