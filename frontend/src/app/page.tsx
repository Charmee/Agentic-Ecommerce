"use client";

import { useEffect, useState } from "react";
import { Search, SlidersHorizontal, X, Bot, ShoppingBag, Zap, Package, MessageSquare, ArrowRight, Star } from "lucide-react";
import { useSession } from "next-auth/react";
import Link from "next/link";
import ChatInterface from "@/components/ChatInterface";
import ProductCard from "@/components/ProductCard";
import EmptyState from "@/components/EmptyState";
import { fetchProducts, fetchRecommendations, Product } from "@/lib/api";

// ── Landing page for unauthenticated users ─────────────────────────────────────

function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-50 via-white to-purple-50">
      {/* Hero */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 pt-20 pb-24 text-center">
        <div className="absolute inset-0 overflow-hidden pointer-events-none -z-10">
          <div className="absolute top-10 left-1/4 w-96 h-96 bg-brand-200/25 rounded-full blur-3xl" />
          <div className="absolute top-40 right-1/4 w-64 h-64 bg-purple-200/20 rounded-full blur-2xl" />
        </div>

        <div className="inline-flex items-center gap-2 bg-brand-50 border border-brand-200/60 text-brand-700 text-xs font-semibold px-4 py-1.5 rounded-full mb-6 shadow-sm">
          <span className="w-1.5 h-1.5 bg-brand-500 rounded-full animate-pulse" />
          Powered by Multi-Agent AI
        </div>

        <h1 className="text-5xl sm:text-7xl font-extrabold tracking-tight mb-6">
          <span className="bg-gradient-to-br from-brand-500 via-brand-600 to-brand-800 bg-clip-text text-transparent">
            Shop Smarter
          </span>
          <br />
          <span className="text-gray-800">with AI</span>
        </h1>

        <p className="text-gray-500 text-xl max-w-xl mx-auto leading-relaxed mb-10">
          Talk to our AI assistant to find the perfect product, compare options, track orders — all in plain language.
        </p>

        <div className="flex items-center justify-center gap-4 flex-wrap">
          <Link
            href="/register"
            className="inline-flex items-center gap-2 bg-brand-600 hover:bg-brand-700 text-white px-7 py-3.5 rounded-xl font-semibold text-base shadow-md hover:shadow-glow-sm transition-all active:scale-95"
          >
            Get Started Free
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            href="/login"
            className="inline-flex items-center gap-2 border border-brand-200 text-brand-700 hover:bg-brand-50 px-7 py-3.5 rounded-xl font-semibold text-base transition-all"
          >
            Sign In
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-5xl mx-auto px-4 sm:px-6 pb-24">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
          {[
            {
              icon: <MessageSquare className="w-6 h-6 text-brand-600" />,
              title: "AI Chat Assistant",
              desc: "Ask anything in natural language — find products, compare specs, get recommendations.",
            },
            {
              icon: <Zap className="w-6 h-6 text-brand-600" />,
              title: "Smart Search",
              desc: "Semantic vector search surfaces the most relevant products even with vague queries.",
            },
            {
              icon: <Package className="w-6 h-6 text-brand-600" />,
              title: "Order Tracking",
              desc: "Place orders and track them in real time — all from a single interface.",
            },
          ].map((f) => (
            <div key={f.title} className="bg-white rounded-2xl border border-purple-100 shadow-card p-6 hover:shadow-card-hover transition-shadow">
              <div className="w-11 h-11 rounded-xl bg-brand-50 flex items-center justify-center mb-4">
                {f.icon}
              </div>
              <h3 className="font-bold text-gray-800 mb-2">{f.title}</h3>
              <p className="text-gray-400 text-sm leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Social proof */}
      <section className="max-w-3xl mx-auto px-4 sm:px-6 pb-24 text-center">
        <div className="flex items-center justify-center gap-1 mb-3">
          {[1,2,3,4,5].map((s) => (
            <Star key={s} className="w-5 h-5 text-amber-400 fill-amber-400" />
          ))}
        </div>
        <p className="text-gray-500 text-lg italic">
          &ldquo;The AI found exactly what I was looking for in seconds. Way better than browsing manually.&rdquo;
        </p>
        <p className="mt-3 text-sm font-semibold text-gray-400">— Early beta user</p>
      </section>

      {/* CTA */}
      <section className="max-w-2xl mx-auto px-4 sm:px-6 pb-24 text-center">
        <div className="bg-gradient-to-br from-brand-600 to-brand-800 rounded-3xl p-10 shadow-glow-md text-white">
          <Bot className="w-12 h-12 mx-auto mb-4 opacity-90" />
          <h2 className="text-2xl font-bold mb-2">Ready to try it?</h2>
          <p className="text-brand-200 mb-6 text-sm">Create a free account and start chatting with ShopBot AI.</p>
          <Link
            href="/register"
            className="inline-flex items-center gap-2 bg-white text-brand-700 hover:bg-brand-50 px-6 py-3 rounded-xl font-semibold transition-all shadow-md"
          >
            <ShoppingBag className="w-4 h-4" />
            Create Free Account
          </Link>
        </div>
      </section>
    </div>
  );
}

// ── App page for authenticated users ──────────────────────────────────────────

function AppPage({ userId }: { userId?: number }) {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [maxPrice, setMaxPrice] = useState<string>("");
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [recommendations, setRecommendations] = useState<Product[]>([]);
  const [recSource, setRecSource] = useState<string>("");

  const loadProducts = async (query?: string) => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { limit: 12 };
      if (query) params.q = query;
      if (maxPrice) params.max_price = Number(maxPrice);
      if (selectedCategory) params.category = selectedCategory;

      const data = await fetchProducts(params as any);
      setProducts(data.products);
    } catch (err) {
      console.error("Failed to load products:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProducts();
    fetchRecommendations(userId).then((data) => {
      setRecommendations(data.recommendations);
      setRecSource(data.source);
    }).catch(() => {});
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    loadProducts(searchQuery);
  };

  const clearFilters = () => {
    setSearchQuery("");
    setMaxPrice("");
    setSelectedCategory("");
    loadProducts();
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Hero */}
      <div className="relative text-center mb-12 py-8">
        <div className="absolute inset-0 overflow-hidden pointer-events-none -z-10">
          <div className="absolute top-0 left-1/4 w-64 h-64 bg-brand-200/20 rounded-full blur-3xl" />
          <div className="absolute bottom-0 right-1/4 w-48 h-48 bg-brand-300/15 rounded-full blur-2xl" />
        </div>
        <div className="inline-flex items-center gap-2 bg-brand-50 border border-brand-200/60 text-brand-700 text-xs font-semibold px-4 py-1.5 rounded-full mb-5 shadow-sm">
          <span className="w-1.5 h-1.5 bg-brand-500 rounded-full animate-pulse-slow" />
          Powered by Multi-Agent AI
        </div>
        <h1 className="text-5xl sm:text-6xl font-extrabold mb-4 tracking-tight">
          <span className="bg-gradient-to-br from-brand-500 via-brand-600 to-brand-800 bg-clip-text text-transparent drop-shadow-sm">
            AI-Powered Shopping
          </span>
        </h1>
        <p className="text-gray-500/90 text-lg max-w-lg mx-auto leading-relaxed">
          Ask our AI anything. Find the perfect product, compare options, and shop smarter.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
        {/* Chat Column */}
        <div className="lg:col-span-2">
          <div className="h-[600px] lg:sticky lg:top-24">
            <ChatInterface />
          </div>
        </div>

        {/* Products Column */}
        <div className="lg:col-span-3">
          {/* Search + Filters */}
          <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-card border border-purple-100/70 p-4 mb-6 hover:shadow-card-hover transition-shadow">
            <form onSubmit={handleSearch} className="flex gap-2 mb-3">
              <div className="flex-1 relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search products..."
                  className="w-full pl-9 pr-4 py-2.5 rounded-xl border border-gray-200 focus:border-brand-400 focus:ring-2 focus:ring-brand-100 outline-none text-sm"
                />
              </div>
              <button
                type="submit"
                className="bg-brand-600 text-white px-4 py-2.5 rounded-xl hover:bg-brand-700 transition-colors font-medium text-sm"
              >
                Search
              </button>
            </form>

            <div className="flex gap-3 flex-wrap">
              <div className="flex items-center gap-2">
                <SlidersHorizontal className="w-4 h-4 text-gray-400" />
                <span className="text-sm text-gray-500">Filters:</span>
              </div>
              <input
                type="number"
                value={maxPrice}
                onChange={(e) => setMaxPrice(e.target.value)}
                placeholder="Max price (₹)"
                className="px-3 py-1.5 rounded-lg border border-gray-200 text-sm w-36 focus:border-brand-400 outline-none"
              />
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="px-3 py-1.5 rounded-lg border border-gray-200 text-sm focus:border-brand-400 outline-none"
              >
                <option value="">All Categories</option>
                <option value="laptops">Laptops</option>
                <option value="smartphones">Smartphones</option>
                <option value="audio">Audio</option>
                <option value="keyboards">Keyboards</option>
                <option value="monitors">Monitors</option>
                <option value="mice">Mice</option>
                <option value="tablets">Tablets</option>
                <option value="cameras">Cameras</option>
              </select>
              {(searchQuery || maxPrice || selectedCategory) && (
                <button
                  onClick={clearFilters}
                  className="flex items-center gap-1 text-sm text-red-500 hover:text-red-700 transition-colors"
                >
                  <X className="w-3 h-3" />
                  Clear
                </button>
              )}
            </div>
          </div>

          {/* Product Grid */}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="card h-64 overflow-hidden relative">
                  <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/60 to-transparent bg-[length:200%_100%] animate-shimmer" />
                  <div className="h-48 bg-gradient-to-br from-gray-100 to-purple-50 rounded-t-2xl" />
                  <div className="p-4 space-y-2">
                    <div className="h-3 bg-gray-100 rounded-full w-3/4" />
                    <div className="h-3 bg-gray-100 rounded-full w-1/2" />
                  </div>
                </div>
              ))}
            </div>
          ) : products.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
              {products.map((product) => (
                <ProductCard
                  key={product.id}
                  product={product}
                  userId={userId}
                  onAddedToCart={() => {}}
                />
              ))}
            </div>
          ) : (
            <EmptyState
              icon={<Search className="w-12 h-12 text-brand-300" />}
              message="No products found"
              subMessage="Try a different search or clear filters"
            />
          )}
        </div>
      </div>

      {/* Recommendations */}
      {recommendations.length > 0 && (
        <div className="mt-12">
          <h2 className="text-lg font-bold text-gray-800 mb-4">
            {recSource === "purchase_history" ? "Top picks for you" : "You might like"}
          </h2>
          <div className="flex gap-4 overflow-x-auto pb-2 -mx-1 px-1">
            {recommendations.map((product, i) => (
              <div key={product.id ?? i} className="min-w-[220px]">
                <ProductCard
                  product={product}
                  userId={userId}
                  onAddedToCart={() => {}}
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ── Root page — switches based on auth status ──────────────────────────────────

export default function HomePage() {
  const { data: session, status } = useSession();

  if (status === "loading") {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin" />
      </div>
    );
  }

  if (!session) {
    return <LandingPage />;
  }

  return <AppPage userId={session.user?.user_id} />;
}
