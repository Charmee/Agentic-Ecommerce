"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import {
  ShoppingCart,
  Trash2,
  ArrowRight,
  Package,
  ShoppingBag,
} from "lucide-react";
import { useSession } from "next-auth/react";
import { fetchCart, removeFromCart, Cart } from "@/lib/api";
import { formatPrice } from "@/lib/utils";
import LoadingSkeleton from "@/components/LoadingSkeleton";
import OrderSummary from "@/components/OrderSummary";

export default function CartPage() {
  const { data: session } = useSession();
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState(true);
  const [removing, setRemoving] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadCart = async () => {
    try {
      const data = await fetchCart(session?.user?.user_id);
      setCart(data);
      setError(null);
    } catch (err: any) {
      setError(err?.message ?? 'Failed to load cart.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCart();
  }, [session?.user?.user_id]);

  const handleRemove = async (productId: number) => {
    setRemoving(productId);
    try {
      await removeFromCart(productId, session?.user?.user_id);
      await loadCart();
    } finally {
      setRemoving(null);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12">
        <LoadingSkeleton rows={3} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="p-4 bg-red-50 border border-red-100 rounded-xl text-sm text-red-600">
          {error}
        </div>
      </div>
    );
  }

  if (!cart) {
    return null;
  }

  const isEmpty = cart.items.length === 0;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-6 flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-brand-50 ring-1 ring-brand-200/60 flex items-center justify-center">
          <ShoppingCart className="w-5 h-5 text-brand-600" />
        </div>
        Shopping Cart
      </h1>

      {isEmpty ? (
        <div className="text-center py-20 bg-white rounded-2xl border border-purple-50 shadow-sm">
          <ShoppingBag className="w-20 h-20 text-brand-200 animate-float mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-400 mb-2">
            Your cart is empty
          </h2>
          <p className="text-gray-300 mb-6">
            Ask our AI assistant to help you find products!
          </p>
          <Link
            href="/"
            className="bg-brand-600 text-white px-6 py-3 rounded-xl font-medium hover:bg-brand-700 transition-colors inline-flex items-center gap-2"
          >
            <ShoppingBag className="w-4 h-4" />
            Start Shopping
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Items */}
          <div className="lg:col-span-2 space-y-4">
            {cart.items.map((item) => (
              <div
                key={item.cart_item_id}
                className="bg-white rounded-2xl border border-purple-50 shadow-card hover:shadow-card-hover transition-all p-4 flex gap-4 animate-fade-in"
              >
                {/* Image */}
                <div className="relative w-20 h-20 flex-shrink-0 rounded-xl overflow-hidden bg-gradient-to-br from-brand-50/40 to-purple-50/60 ring-1 ring-purple-100/40">
                  {item.image_url ? (
                    <Image
                      src={item.image_url}
                      alt={item.name}
                      fill
                      className="object-cover"
                      sizes="80px"
                    />
                  ) : (
                    <Package className="w-10 h-10 text-gray-200 m-auto" />
                  )}
                </div>

                {/* Info */}
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-semibold text-brand-600 uppercase">
                    {item.brand}
                  </p>
                  <p className="font-semibold text-gray-800 text-sm leading-tight">
                    {item.name}
                  </p>
                  <div className="flex items-center justify-between mt-2">
                    <div>
                      <span className="text-gray-500 text-xs">
                        ₹{formatPrice(item.unit_price)} × {item.quantity}
                      </span>
                      <p className="font-bold text-gray-900">
                        ₹{formatPrice(item.line_total)}
                      </p>
                    </div>
                    <button
                      onClick={() => handleRemove(item.product_id)}
                      disabled={removing === item.product_id}
                      className="p-2 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all hover:scale-110 active:scale-95 disabled:opacity-50"
                    >
                      {removing === item.product_id ? (
                        <span className="w-4 h-4 border-2 border-red-300 border-t-red-600 rounded-full animate-spin block" />
                      ) : (
                        <Trash2 className="w-4 h-4" />
                      )}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="card p-6 sticky top-24">
              <h2 className="text-lg font-bold text-gray-800 mb-4">
                Order Summary
              </h2>
              <OrderSummary
                subtotal={cart.subtotal}
                itemCount={cart.item_count}
                showUpsell
              />

              <Link
                href="/checkout"
                className="btn-primary w-full mt-6 py-3 text-center flex items-center justify-center gap-2 shadow-md hover:shadow-lg"
              >
                Proceed to Checkout
                <ArrowRight className="w-4 h-4" />
              </Link>

              <Link
                href="/"
                className="w-full text-center text-brand-600 hover:text-brand-800 text-sm mt-3 block"
              >
                ← Continue Shopping
              </Link>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
