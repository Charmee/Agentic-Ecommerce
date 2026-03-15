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
import { fetchCart, removeFromCart, Cart } from "@/lib/api";

export default function CartPage() {
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState(true);
  const [removing, setRemoving] = useState<number | null>(null);

  const loadCart = async () => {
    try {
      const data = await fetchCart();
      setCart(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCart();
  }, []);

  const handleRemove = async (productId: number) => {
    setRemoving(productId);
    try {
      await removeFromCart(productId);
      await loadCart();
    } finally {
      setRemoving(null);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="animate-pulse space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-white rounded-2xl h-24 border border-purple-50" />
          ))}
        </div>
      </div>
    );
  }

  const isEmpty = !cart || cart.items.length === 0;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-6 flex items-center gap-3">
        <ShoppingCart className="w-8 h-8 text-brand-600" />
        Shopping Cart
      </h1>

      {isEmpty ? (
        <div className="text-center py-20 bg-white rounded-2xl border border-purple-50 shadow-sm">
          <ShoppingBag className="w-20 h-20 text-gray-100 mx-auto mb-4" />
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
                className="bg-white rounded-2xl border border-purple-50 shadow-sm p-4 flex gap-4 animate-fade-in"
              >
                {/* Image */}
                <div className="relative w-20 h-20 flex-shrink-0 rounded-xl overflow-hidden bg-gray-50">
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
                        ₹{item.unit_price.toLocaleString("en-IN")} × {item.quantity}
                      </span>
                      <p className="font-bold text-gray-900">
                        ₹{item.line_total.toLocaleString("en-IN")}
                      </p>
                    </div>
                    <button
                      onClick={() => handleRemove(item.product_id)}
                      disabled={removing === item.product_id}
                      className="p-2 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors disabled:opacity-50"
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
            <div className="bg-white rounded-2xl border border-purple-50 shadow-sm p-6 sticky top-24">
              <h2 className="text-lg font-bold text-gray-800 mb-4">
                Order Summary
              </h2>
              <div className="space-y-2 mb-4">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">
                    Subtotal ({cart.item_count} items)
                  </span>
                  <span className="font-medium">
                    ₹{cart.subtotal.toLocaleString("en-IN")}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">Shipping</span>
                  <span className="font-medium text-green-600">
                    {cart.subtotal >= 999 ? "FREE" : "₹99"}
                  </span>
                </div>
              </div>
              <div className="border-t border-gray-100 pt-4 mb-6">
                <div className="flex justify-between font-bold text-lg">
                  <span>Total</span>
                  <span className="text-brand-700">
                    ₹
                    {(
                      cart.subtotal + (cart.subtotal >= 999 ? 0 : 99)
                    ).toLocaleString("en-IN")}
                  </span>
                </div>
              </div>

              {cart.subtotal < 999 && (
                <div className="bg-amber-50 border border-amber-200 rounded-xl p-3 mb-4 text-xs text-amber-700">
                  Add ₹{(999 - cart.subtotal).toLocaleString("en-IN")} more for
                  FREE shipping!
                </div>
              )}

              <Link
                href="/checkout"
                className="w-full bg-brand-600 hover:bg-brand-700 text-white py-3 rounded-xl font-semibold text-center flex items-center justify-center gap-2 transition-colors shadow-md hover:shadow-lg"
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
