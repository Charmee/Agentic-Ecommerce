"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  CheckCircle,
  CreditCard,
  MapPin,
  Package,
  ShoppingBag,
  ArrowLeft,
} from "lucide-react";
import { checkoutCart, fetchCart, Cart } from "@/lib/api";

type CheckoutStep = "address" | "payment" | "confirm" | "success";

export default function CheckoutPage() {
  const router = useRouter();
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [step, setStep] = useState<CheckoutStep>("address");
  const [orderResult, setOrderResult] = useState<any>(null);

  const [address, setAddress] = useState({
    name: "Demo User",
    phone: "+91 98765 43210",
    street: "123, MG Road, Koramangala",
    city: "Bengaluru",
    state: "Karnataka",
    pincode: "560034",
  });

  useEffect(() => {
    fetchCart()
      .then(setCart)
      .finally(() => setLoading(false));
  }, []);

  const fullAddress = `${address.name}, ${address.street}, ${address.city}, ${address.state} - ${address.pincode}. Ph: ${address.phone}`;

  const handlePlaceOrder = async () => {
    setSubmitting(true);
    try {
      const result = await checkoutCart(1, fullAddress);
      if (result.success !== false) {
        setOrderResult(result);
        setStep("success");
      } else {
        alert(result.message || "Checkout failed. Please try again.");
      }
    } catch (err: any) {
      alert("Checkout failed. Is the backend running?");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-12 animate-pulse">
        <div className="h-8 bg-gray-100 rounded mb-6 w-1/3" />
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-16 bg-white rounded-2xl border border-purple-50" />
          ))}
        </div>
      </div>
    );
  }

  if (!cart || cart.items.length === 0) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center">
        <ShoppingBag className="w-16 h-16 text-gray-200 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-400 mb-4">
          Your cart is empty
        </h2>
        <button
          onClick={() => router.push("/")}
          className="bg-brand-600 text-white px-6 py-3 rounded-xl hover:bg-brand-700 transition-colors"
        >
          Go Shopping
        </button>
      </div>
    );
  }

  // ── Success Screen ──────────────────────────────────────────────────────────
  if (step === "success" && orderResult) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-12">
        <div className="bg-white rounded-2xl border border-green-100 shadow-lg p-8 text-center">
          <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <CheckCircle className="w-12 h-12 text-green-500" />
          </div>
          <h1 className="text-2xl font-bold text-gray-800 mb-2">
            Order Placed Successfully! 🎉
          </h1>
          <p className="text-gray-500 mb-6">
            Your order has been confirmed and is being processed.
          </p>

          <div className="bg-gray-50 rounded-xl p-4 mb-6 text-left">
            <div className="flex justify-between mb-2">
              <span className="text-gray-500 text-sm">Order Number</span>
              <span className="font-bold text-brand-700">
                {orderResult.order_number}
              </span>
            </div>
            <div className="flex justify-between mb-2">
              <span className="text-gray-500 text-sm">Total Amount</span>
              <span className="font-bold">
                ₹{orderResult.total?.toLocaleString("en-IN")}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500 text-sm">Estimated Delivery</span>
              <span className="font-medium text-green-600">
                {orderResult.estimated_delivery}
              </span>
            </div>
          </div>

          <div className="flex gap-3">
            <button
              onClick={() => router.push("/orders")}
              className="flex-1 bg-brand-600 text-white py-3 rounded-xl font-semibold hover:bg-brand-700 transition-colors"
            >
              Track Order
            </button>
            <button
              onClick={() => router.push("/")}
              className="flex-1 border border-brand-200 text-brand-600 py-3 rounded-xl font-semibold hover:bg-brand-50 transition-colors"
            >
              Continue Shopping
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ── Checkout Form ───────────────────────────────────────────────────────────
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
      <div className="flex items-center gap-3 mb-6">
        <button
          onClick={() => router.push("/cart")}
          className="p-2 hover:bg-gray-100 rounded-xl transition-colors"
        >
          <ArrowLeft className="w-5 h-5 text-gray-600" />
        </button>
        <h1 className="text-2xl font-bold text-gray-800">Checkout</h1>
      </div>

      {/* Steps */}
      <div className="flex items-center gap-2 mb-8">
        {(["address", "payment", "confirm"] as CheckoutStep[]).map((s, i) => (
          <div key={s} className="flex items-center gap-2">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                step === s
                  ? "bg-brand-600 text-white"
                  : ["address", "payment", "confirm"].indexOf(step) >
                    ["address", "payment", "confirm"].indexOf(s)
                  ? "bg-green-500 text-white"
                  : "bg-gray-100 text-gray-400"
              }`}
            >
              {i + 1}
            </div>
            <span
              className={`text-sm font-medium capitalize ${
                step === s ? "text-brand-700" : "text-gray-400"
              }`}
            >
              {s}
            </span>
            {i < 2 && <div className="w-8 h-px bg-gray-200" />}
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Form */}
        <div className="lg:col-span-2">
          {step === "address" && (
            <div className="bg-white rounded-2xl border border-purple-50 shadow-sm p-6">
              <h2 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
                <MapPin className="w-5 h-5 text-brand-600" />
                Delivery Address
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {(Object.keys(address) as Array<keyof typeof address>).map(
                  (field) => (
                    <div
                      key={field}
                      className={
                        field === "street" ? "sm:col-span-2" : ""
                      }
                    >
                      <label className="block text-sm text-gray-500 mb-1 capitalize">
                        {field === "street" ? "Street Address" : field}
                      </label>
                      <input
                        type="text"
                        value={address[field]}
                        onChange={(e) =>
                          setAddress((prev) => ({
                            ...prev,
                            [field]: e.target.value,
                          }))
                        }
                        className="w-full px-3 py-2.5 rounded-xl border border-gray-200 focus:border-brand-400 focus:ring-2 focus:ring-brand-100 outline-none text-sm"
                      />
                    </div>
                  )
                )}
              </div>
              <button
                onClick={() => setStep("payment")}
                className="mt-6 bg-brand-600 text-white px-6 py-3 rounded-xl font-semibold hover:bg-brand-700 transition-colors"
              >
                Continue to Payment →
              </button>
            </div>
          )}

          {step === "payment" && (
            <div className="bg-white rounded-2xl border border-purple-50 shadow-sm p-6">
              <h2 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
                <CreditCard className="w-5 h-5 text-brand-600" />
                Payment Method
              </h2>
              <div className="space-y-3">
                {[
                  { id: "cod", label: "Cash on Delivery", desc: "Pay when your order arrives" },
                  { id: "upi", label: "UPI", desc: "PhonePe, GPay, Paytm" },
                  { id: "card", label: "Credit / Debit Card", desc: "Visa, Mastercard, RuPay" },
                ].map((method) => (
                  <label
                    key={method.id}
                    className="flex items-center gap-3 p-4 rounded-xl border border-gray-200 hover:border-brand-400 cursor-pointer group transition-colors"
                  >
                    <input
                      type="radio"
                      name="payment"
                      defaultChecked={method.id === "cod"}
                      className="accent-brand-600"
                    />
                    <div>
                      <p className="font-medium text-gray-800">{method.label}</p>
                      <p className="text-xs text-gray-400">{method.desc}</p>
                    </div>
                  </label>
                ))}
              </div>
              <div className="flex gap-3 mt-6">
                <button
                  onClick={() => setStep("address")}
                  className="px-4 py-3 border border-gray-200 rounded-xl text-gray-600 hover:bg-gray-50 transition-colors"
                >
                  ← Back
                </button>
                <button
                  onClick={() => setStep("confirm")}
                  className="flex-1 bg-brand-600 text-white py-3 rounded-xl font-semibold hover:bg-brand-700 transition-colors"
                >
                  Review Order →
                </button>
              </div>
            </div>
          )}

          {step === "confirm" && (
            <div className="bg-white rounded-2xl border border-purple-50 shadow-sm p-6">
              <h2 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
                <Package className="w-5 h-5 text-brand-600" />
                Review Order
              </h2>
              <div className="space-y-3 mb-6">
                {cart.items.map((item) => (
                  <div key={item.cart_item_id} className="flex justify-between text-sm">
                    <span className="text-gray-600">
                      {item.name} × {item.quantity}
                    </span>
                    <span className="font-medium">
                      ₹{item.line_total.toLocaleString("en-IN")}
                    </span>
                  </div>
                ))}
              </div>
              <div className="bg-gray-50 rounded-xl p-3 text-sm mb-6">
                <p className="text-gray-500 text-xs mb-1">Shipping to:</p>
                <p className="text-gray-700">{fullAddress}</p>
              </div>
              <div className="flex gap-3">
                <button
                  onClick={() => setStep("payment")}
                  className="px-4 py-3 border border-gray-200 rounded-xl text-gray-600 hover:bg-gray-50 transition-colors"
                >
                  ← Back
                </button>
                <button
                  onClick={handlePlaceOrder}
                  disabled={submitting}
                  className="flex-1 bg-green-600 text-white py-3 rounded-xl font-semibold hover:bg-green-700 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
                >
                  {submitting ? (
                    <>
                      <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      Placing Order...
                    </>
                  ) : (
                    <>
                      <CheckCircle className="w-4 h-4" />
                      Place Order
                    </>
                  )}
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Summary */}
        <div>
          <div className="bg-white rounded-2xl border border-purple-50 shadow-sm p-5 sticky top-24">
            <h3 className="font-bold text-gray-800 mb-3">
              Order Summary
            </h3>
            <div className="space-y-1 text-sm mb-3">
              <div className="flex justify-between">
                <span className="text-gray-500">
                  Items ({cart.item_count})
                </span>
                <span>₹{cart.subtotal.toLocaleString("en-IN")}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Shipping</span>
                <span className={cart.subtotal >= 999 ? "text-green-600" : ""}>
                  {cart.subtotal >= 999 ? "FREE" : "₹99"}
                </span>
              </div>
            </div>
            <div className="border-t pt-3">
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
          </div>
        </div>
      </div>
    </div>
  );
}
