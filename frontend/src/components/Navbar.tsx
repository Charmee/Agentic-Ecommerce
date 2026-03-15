"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import { ShoppingCart, Bot, Package, Zap, LogIn, LogOut, User } from "lucide-react";
import { useSession, signOut } from "next-auth/react";
import { fetchCart } from "@/lib/api";

export default function Navbar() {
  const [cartCount, setCartCount] = useState(0);
  const pathname = usePathname();
  const { data: session } = useSession();

  useEffect(() => {
    const loadCart = async () => {
      try {
        const cart = await fetchCart(session?.user?.user_id);
        setCartCount(cart.item_count || 0);
      } catch {}
    };
    loadCart();

    // Refresh cart count every 5 seconds
    const interval = setInterval(loadCart, 5000);
    return () => clearInterval(interval);
  }, [session?.user?.user_id]);

  return (
    <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-lg border-b border-purple-100 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-2 group">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-brand-700
                            flex items-center justify-center shadow-glow-sm
                            group-hover:shadow-glow-md transition-all duration-300 group-hover:scale-105">
              <Bot className="w-5 h-5 text-white" />
            </div>
            <span className="text-xl font-bold bg-gradient-to-r from-brand-600 to-brand-800 bg-clip-text text-transparent">
              ShopBot AI
            </span>
          </Link>

          {/* Nav Links */}
          <div className="hidden md:flex items-center gap-6">
            <Link
              href="/"
              className={`font-medium transition-all duration-200 flex items-center gap-1.5 px-3 py-1.5 rounded-lg ${
                pathname === "/"
                  ? "text-brand-700 bg-brand-50 shadow-sm"
                  : "text-gray-600 hover:text-brand-600 hover:bg-brand-50/60"
              }`}
            >
              <Zap className="w-4 h-4" />
              Shop
            </Link>
            <Link
              href="/orders"
              className={`font-medium transition-all duration-200 flex items-center gap-1.5 px-3 py-1.5 rounded-lg ${
                pathname === "/orders"
                  ? "text-brand-700 bg-brand-50 shadow-sm"
                  : "text-gray-600 hover:text-brand-600 hover:bg-brand-50/60"
              }`}
            >
              <Package className="w-4 h-4" />
              Orders
            </Link>
          </div>

          {/* Right side: Cart + Auth */}
          <div className="flex items-center gap-3">
            {/* Cart */}
            <Link
              href="/cart"
              className="relative flex items-center gap-2 bg-brand-600 hover:bg-brand-700 text-white px-4 py-2 rounded-xl font-medium transition-all shadow-md hover:shadow-glow-sm active:scale-95"
            >
              <ShoppingCart className="w-4 h-4" />
              <span className="hidden sm:inline">Cart</span>
              {cartCount > 0 && (
                <span className="absolute -top-2 -right-2 w-5 h-5 bg-red-500 text-white text-xs font-bold rounded-full flex items-center justify-center animate-bounce">
                  {cartCount}
                </span>
              )}
            </Link>

            {/* Auth */}
            {session ? (
              <div className="flex items-center gap-2">
                <span className="hidden sm:flex items-center gap-1.5 text-sm font-medium text-brand-700 bg-brand-50 px-3 py-1.5 rounded-lg">
                  <User className="w-4 h-4" />
                  {session.user?.name}
                </span>
                <button
                  onClick={() => signOut({ callbackUrl: "/" })}
                  className="flex items-center gap-1.5 text-sm font-medium text-gray-600 hover:text-brand-700 hover:bg-brand-50 px-3 py-1.5 rounded-lg transition-all"
                >
                  <LogOut className="w-4 h-4" />
                  <span className="hidden sm:inline">Logout</span>
                </button>
              </div>
            ) : (
              <Link
                href="/login"
                className="flex items-center gap-1.5 text-sm font-medium text-gray-600 hover:text-brand-700 hover:bg-brand-50 px-3 py-1.5 rounded-lg transition-all"
              >
                <LogIn className="w-4 h-4" />
                <span className="hidden sm:inline">Login</span>
              </Link>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
