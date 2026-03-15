"use client";

import Image from "next/image";
import { useState } from "react";
import { ShoppingCart, Star, Zap, Check, Heart } from "lucide-react";
import { addToCart, Product } from "@/lib/api";
import { formatPrice } from "@/lib/utils";

interface ProductCardProps {
  product: Product;
  onAddedToCart?: () => void;
  userId?: number;
}

export default function ProductCard({ product, onAddedToCart, userId }: ProductCardProps) {
  const [loading, setLoading] = useState(false);
  const [added, setAdded] = useState(false);

  const handleAddToCart = async () => {
    setLoading(true);
    try {
      await addToCart(product.id, 1, userId);
      setAdded(true);
      onAddedToCart?.();
      setTimeout(() => setAdded(false), 2000);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const savings = product.original_price
    ? product.original_price - product.price
    : 0;

  return (
    <div className="bg-white rounded-2xl shadow-card hover:shadow-card-hover hover:-translate-y-0.5 transition-all duration-300 overflow-hidden group border border-purple-50 hover:border-brand-200 animate-fade-in">
      {/* Image */}
      <div className="relative h-48 bg-gradient-to-br from-brand-50/40 to-purple-50/60 overflow-hidden">
        {product.image_url ? (
          <Image
            src={product.image_url}
            alt={product.name}
            fill
            className="object-cover group-hover:scale-105 transition-transform duration-500"
            sizes="(max-width: 768px) 100vw, 33vw"
          />
        ) : (
          <div className="flex items-center justify-center h-full">
            <ShoppingCart className="w-16 h-16 text-brand-200" />
          </div>
        )}

        {/* Discount badge */}
        {product.discount_percent > 0 && (
          <div className="absolute top-3 left-3 bg-gradient-to-r from-red-500 to-rose-500 text-white text-xs font-bold px-2.5 py-1 rounded-full shadow-md">
            -{product.discount_percent}%
          </div>
        )}

        {/* Wishlist button */}
        <button className="absolute top-3 right-3 w-8 h-8 bg-white/90 backdrop-blur-sm
                           rounded-full flex items-center justify-center shadow-md
                           opacity-0 group-hover:opacity-100 transition-all duration-200
                           hover:bg-brand-50 hover:scale-110 active:scale-95"
                aria-label="Add to wishlist">
          <Heart className="w-4 h-4 text-brand-400" />
        </button>

        {/* Out of stock overlay */}
        {!product.in_stock && (
          <div className="absolute inset-0 bg-black/40 flex items-center justify-center">
            <span className="text-white font-bold text-sm bg-black/60 px-3 py-1 rounded-full">
              Out of Stock
            </span>
          </div>
        )}
      </div>

      {/* Content */}
      <div className="p-4">
        {/* Brand + Category */}
        <div className="flex items-center justify-between mb-1">
          <span className="text-xs font-semibold text-brand-600 uppercase tracking-wider">
            {product.brand}
          </span>
          {product.category && (
            <span className="text-xs text-gray-400">{product.category}</span>
          )}
        </div>

        {/* Name */}
        <h3 className="font-semibold text-gray-800 text-sm leading-tight mb-2 line-clamp-2 group-hover:text-brand-800 transition-colors duration-200">
          {product.name}
        </h3>

        {/* Rating */}
        <div className="flex items-center gap-1.5 mb-3">
          <div className="flex">
            {[1, 2, 3, 4, 5].map((star) => (
              <Star
                key={star}
                className={`w-3.5 h-3.5 ${
                  star <= Math.round(product.rating)
                    ? "text-amber-400 fill-amber-400"
                    : "text-gray-200 fill-gray-200"
                }`}
              />
            ))}
          </div>
          <span className="text-xs text-gray-500">
            {product.rating.toFixed(1)} ({(product.review_count ?? 0).toLocaleString()})
          </span>
        </div>

        {/* Price */}
        <div className="flex items-center gap-2 mb-3">
          <span className="text-xl font-bold text-gray-900">
            ₹{formatPrice(product.price)}
          </span>
          {product.original_price && (
            <span className="text-sm text-gray-400 line-through">
              ₹{formatPrice(product.original_price)}
            </span>
          )}
        </div>

        {savings > 0 && (
          <div className="flex items-center gap-1 text-green-600 text-xs font-medium mb-3">
            <Zap className="w-3 h-3" />
            Save ₹{formatPrice(savings)}
          </div>
        )}

        {/* Tags */}
        {(product.tags?.length ?? 0) > 0 && (
          <div className="flex flex-wrap gap-1 mb-3">
            {product.tags.slice(0, 3).map((tag) => (
              <span
                key={tag}
                className="text-xs bg-brand-50 text-brand-700 px-2 py-0.5 rounded-full"
              >
                {tag}
              </span>
            ))}
          </div>
        )}

        {/* Add to Cart */}
        <button
          onClick={handleAddToCart}
          disabled={loading || !product.in_stock || added}
          className={`w-full flex items-center justify-center gap-2 py-2.5 rounded-xl font-semibold text-sm transition-all duration-200 ${
            added
              ? "bg-green-500 text-white"
              : product.in_stock
              ? "bg-gradient-to-r from-brand-600 to-brand-700 hover:from-brand-700 hover:to-brand-800 text-white shadow-md hover:shadow-glow-sm active:scale-95"
              : "bg-gray-100 text-gray-400 cursor-not-allowed"
          }`}
        >
          {added ? (
            <>
              <Check className="w-4 h-4" />
              Added!
            </>
          ) : loading ? (
            <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
          ) : (
            <>
              <ShoppingCart className="w-4 h-4" />
              Add to Cart
            </>
          )}
        </button>
      </div>
    </div>
  );
}
