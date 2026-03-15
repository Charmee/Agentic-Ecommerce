"use client";

import { useEffect, useState } from "react";
import { Search, SlidersHorizontal, X } from "lucide-react";
import ChatInterface from "@/components/ChatInterface";
import ProductCard from "@/components/ProductCard";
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
      <div className="text-center mb-10">
        <h1 className="text-4xl sm:text-5xl font-extrabold mb-3">
          <span className="bg-gradient-to-r from-brand-600 to-brand-800 bg-clip-text text-transparent">
            AI-Powered Shopping
          </span>
        </h1>
        <p className="text-gray-500 text-lg max-w-xl mx-auto">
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
          <div className="bg-white rounded-2xl shadow-sm border border-purple-50 p-4 mb-6">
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
              {[...Array(6)].map((_, i) => (
                <div
                  key={i}
                  className="bg-white rounded-2xl h-64 animate-pulse border border-purple-50"
                >
                  <div className="h-48 bg-gray-100 rounded-t-2xl" />
                  <div className="p-4 space-y-2">
                    <div className="h-3 bg-gray-100 rounded w-3/4" />
                    <div className="h-3 bg-gray-100 rounded w-1/2" />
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
            <div className="text-center py-16 bg-white rounded-2xl border border-purple-50">
              <Search className="w-12 h-12 text-gray-200 mx-auto mb-3" />
              <p className="text-gray-400 font-medium">No products found</p>
              <p className="text-gray-300 text-sm">Try a different search or clear filters</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
