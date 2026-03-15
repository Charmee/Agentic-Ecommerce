import { formatPrice } from "@/lib/utils";

interface OrderSummaryProps {
  subtotal: number;
  itemCount: number;
  showUpsell?: boolean;
}

export default function OrderSummary({
  subtotal,
  itemCount,
  showUpsell = false,
}: OrderSummaryProps) {
  const shipping = subtotal >= 999 ? 0 : 99;
  const total = subtotal + shipping;

  return (
    <>
      <div className="space-y-2 mb-4">
        <div className="flex justify-between text-sm">
          <span className="text-gray-500">Subtotal ({itemCount} items)</span>
          <span className="font-medium">₹{formatPrice(subtotal)}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-500">Shipping</span>
          <span className="font-medium text-green-600">
            {shipping === 0 ? "FREE" : "₹99"}
          </span>
        </div>
      </div>
      <div className="border-t border-gray-100 pt-4">
        <div className="flex justify-between font-bold text-lg">
          <span>Total</span>
          <span className="text-brand-700">₹{formatPrice(total)}</span>
        </div>
      </div>
      {showUpsell && subtotal < 999 && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-3 mt-4 text-xs text-amber-700">
          Add ₹{formatPrice(999 - subtotal)} more for FREE shipping!
        </div>
      )}
    </>
  );
}
