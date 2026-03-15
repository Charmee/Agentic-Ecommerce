"use client";

import { useEffect, useState } from "react";
import { Search, SlidersHorizontal, X } from "lucide-react";
import ChatInterface from "@/components/ChatInterface";
import ProductCard from "@/components/ProductCard";
import EmptyState from "@/components/EmptyState";
import { fetchProducts, Product } from "@/lib/api";

export default function HomePage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [maxPrice, setMaxPrice] = useState<string>("");
  const [selectedCategory, setSelectedCategory] = useState<string>("");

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
        {/* Decorative orbs */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none -z-10">
          <div className="absolute top-0 left-1/4 w-64 h-64 bg-brand-200/20 rounded-full blur-3xl" />
          <div className="absolute bottom-0 right-1/4 w-48 h-48 bg-brand-300/15 rounded-full blur-2xl" />
        </div>
        {/* Eyebrow badge */}
        <div className="inline-flex items-center gap-2 bg-brand-50 border border-brand-200/60
                        text-brand-700 text-xs font-semibold px-4 py-1.5 rounded-full mb-5 shadow-sm">
          <span className="w-1.5 h-1.5 bg-brand-500 rounded-full animate-pulse-slow" />
          Powered by Multi-Agent AI
        </div>
        <h1 className="text-5xl sm:text-6xl font-extrabold mb-4 tracking-tight">
          <span className="bg-gradient-to-br from-brand-500 via-brand-600 to-brand-800
                           bg-clip-text text-transparent drop-shadow-sm">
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
                  <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/60
                                  to-transparent bg-[length:200%_100%] animate-shimmer" />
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
    </div>
  );
}
