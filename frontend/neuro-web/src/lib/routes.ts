export function getCurrentRoute(): string {
  const route = window.location.hash.replace(/^#/, "");
  return route || "/";
}

export function navigate(route: string): void {
  window.location.hash = route;
}
