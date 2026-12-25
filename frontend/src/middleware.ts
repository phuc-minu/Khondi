import { clerkMiddleware } from "@clerk/nextjs/server";
import { NextResponse, type NextFetchEvent, type NextRequest } from "next/server";
import { safeRedirect } from "./lib/redirect";

const accountMiddleware = clerkMiddleware(async (auth, request) => {
  const { pathname, searchParams } = request.nextUrl;
  const { userId } = await auth();
  if (pathname === "/") return NextResponse.redirect(new URL(userId ? "/home" : "/login", request.url));
  if ((pathname === "/home" || pathname === "/budget") && !userId) {
    const login = new URL("/login", request.url);
    login.searchParams.set("redirect_url", pathname);
    return NextResponse.redirect(login);
  }
  if (pathname.startsWith("/login") && userId) {
    return NextResponse.redirect(new URL(safeRedirect(searchParams.get("redirect_url")), request.url));
  }
}, () => ({ publishableKey: process.env.CLERK_PUBLISHABLE_KEY }));

export function middleware(request: NextRequest, event: NextFetchEvent) {
  if (!process.env.CLERK_PUBLISHABLE_KEY?.trim() || !process.env.CLERK_SECRET_KEY?.trim()) {
    if (["/api/budget", "/api/budget/anywhere", "/api/budget/anywhere/detail"].includes(request.nextUrl.pathname)) {
      return NextResponse.json({ code: "auth_not_configured", message: "Sign-in is not configured." }, {
        status: 503, headers: { "Cache-Control": "no-store" },
      });
    }
    return NextResponse.rewrite(new URL("/sign-in-unavailable", request.url), {
      status: 503,
      headers: { "Cache-Control": "no-store" },
    });
  }
  return accountMiddleware(request, event);
}

export const config = { matcher: ["/", "/login/:path*", "/home", "/budget", "/api/budget", "/api/budget/anywhere", "/api/budget/anywhere/detail"] };
