"use client";

import { useEffect, useState } from "react";
import { Package, ChevronRight, Clock, CheckCircle, Truck, XCircle } from "lucide-react";
import { useSession } from "next-auth/react";
import { fetchOrders, fetchOrder, Order } from "@/lib/api";
import { formatPrice } from "@/lib/utils";
import LoadingSkeleton from "@/components/LoadingSkeleton";
import EmptyState from "@/components/EmptyState";

const STATUS_CONFIG: Record<
  string,
  { icon: React.ReactNode; color: string; bg: string }
> = {
  pending:    { icon: <Clock className="w-4 h-4" />,       color: "text-amber-600",  bg: "bg-amber-50" },
  confirmed:  { icon: <CheckCircle className="w-4 h-4" />, color: "text-blue-600",   bg: "bg-blue-50" },
  processing: { icon: <Package className="w-4 h-4" />,     color: "text-purple-600", bg: "bg-purple-50" },
  shipped:    { icon: <Truck className="w-4 h-4" />,       color: "text-green-600",  bg: "bg-green-50" },
  delivered:  { icon: <CheckCircle className="w-4 h-4" />, color: "text-green-700",  bg: "bg-green-100" },
  cancelled:  { icon: <XCircle className="w-4 h-4" />,     color: "text-red-600",    bg: "bg-red-50" },
};

export default function OrdersPage() {
  const { data: session } = useSession();
  const [orders, setOrders] = useState<Order[]>([]);
  const [selectedOrder, setSelectedOrder] = useState<
    (Order & { found: boolean; timeline?: Array<{ step: string; timestamp: string; completed: boolean }> }) | null
  >(null);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState<string | null>(null);
  const [trackLoading, setTrackLoading] = useState(false);
  const [trackError, setTrackError] = useState<string | null>(null);

  useEffect(() => {
    fetchOrders(session?.user?.user_id)
      .then((data) => setOrders(data.orders))
      .catch((err: any) => setFetchError(err?.message ?? "Failed to load orders."))
      .finally(() => setLoading(false));
  }, [session?.user?.user_id]);

  const handleTrack = async (order: Order) => {
    const orderNumber = order.order_number ?? '';
    if (!orderNumber) return;
    setTrackLoading(true);
    setTrackError(null);
    try {
      const detail = await fetchOrder(orderNumber, session?.user?.user_id);
      setSelectedOrder(detail);
    } catch (err: any) {
      setTrackError(err?.message ?? 'Failed to load order details.');
    } finally {
      setTrackLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12">
        <LoadingSkeleton rows={3} />
      </div>
    );
  }

  if (fetchError) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12">
        <div className="p-4 bg-red-50 border border-red-100 rounded-xl text-sm text-red-600">
          {fetchError}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 py-8">
      <h1 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-2">
        <Package className="w-7 h-7 text-brand-600" />
        My Orders
      </h1>

      {orders.length === 0 ? (
        <EmptyState
          icon={<Package className="w-16 h-16 text-brand-300" />}
          message="No orders yet"
          subMessage="Place an order and it will appear here"
        />
      ) : (
        <div className="space-y-4">
          {orders.map((order) => {
            const sc = STATUS_CONFIG[order.status] || STATUS_CONFIG.pending;
            return (
              <div
                key={order.order_id}
                className="bg-white rounded-2xl border border-purple-50 shadow-card hover:shadow-card-hover hover:border-brand-100 transition-all duration-200 p-5 animate-fade-in"
              >
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <p className="font-bold text-gray-800 font-mono">
                      {order.order_number}
                    </p>
                    <p className="text-xs text-gray-400">{order.placed_at}</p>
                  </div>
                  <div
                    className={`flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium ${sc.bg} ${sc.color}`}
                  >
                    {sc.icon}
                    {order.status}
                  </div>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-500">
                      {order.item_count} item{(order.item_count || 0) > 1 ? "s" : ""}
                    </p>
                    <p className="font-bold text-gray-900">
                      ₹{formatPrice(order.total)}
                    </p>
                  </div>
                  <button
                    onClick={() => handleTrack(order)}
                    className="flex items-center gap-1 text-brand-600 hover:text-brand-800 text-sm font-medium transition-colors px-3 py-1.5 rounded-lg hover:bg-brand-50"
                  >
                    {trackLoading ? (
                      <span className="w-4 h-4 border-2 border-brand-300 border-t-brand-600 rounded-full animate-spin" />
                    ) : (
                      <>
                        Track <ChevronRight className="w-4 h-4" />
                      </>
                    )}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {trackError && (
        <div className="mt-4 p-3 bg-red-50 border border-red-100 rounded-xl text-sm text-red-600">
          {trackError}
        </div>
      )}

      {/* Order Detail Modal */}
      {selectedOrder && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-end sm:items-center justify-center p-4">
          <div className="bg-white rounded-2xl w-full max-w-lg max-h-[80vh] overflow-y-auto animate-slide-up shadow-2xl ring-1 ring-purple-100/50">
            <div className="p-6">
              <div className="flex items-center justify-between pb-4 border-b border-purple-50 mb-4">
                <div>
                  <h2 className="text-lg font-bold text-gray-800">
                    Order Tracking
                  </h2>
                  <p className="text-xs text-gray-400 mt-0.5">Real-time status updates</p>
                </div>
                <button
                  onClick={() => setSelectedOrder(null)}
                  className="p-2 hover:bg-gray-100 rounded-xl transition-colors text-gray-400"
                >
                  ×
                </button>
              </div>

              <div className="bg-gray-50 rounded-xl p-3 mb-4">
                <p className="font-mono font-bold text-brand-700">
                  {selectedOrder.order_number}
                </p>
              </div>

              {/* Timeline */}
              {selectedOrder.timeline && selectedOrder.timeline.length > 0 && (
                <div className="mb-4">
                  <p className="text-sm font-semibold text-gray-600 mb-2">
                    Status Timeline
                  </p>
                  <div>
                    {selectedOrder.timeline.map((step, i) => {
                      const isLast = i === (selectedOrder.timeline?.length ?? 0) - 1;
                      return (
                        <div key={i} className="flex gap-3">
                          <div className="flex flex-col items-center">
                            <div className={`w-3 h-3 rounded-full mt-1 ring-2 z-10 ${
                              step.completed
                                ? isLast ? "bg-brand-600 ring-brand-200" : "bg-green-400 ring-green-100"
                                : "bg-gray-300 ring-gray-100"
                            }`} />
                            {!isLast && <div className="w-px flex-1 bg-gradient-to-b from-green-300 to-brand-200 my-0.5 min-h-[20px]" />}
                          </div>
                          <div className="pb-4">
                            <span className={`text-sm ${isLast && step.completed ? "text-gray-800 font-medium" : "text-gray-500"}`}>
                              {step.step}
                            </span>
                            <span className="block text-xs text-gray-400">{step.timestamp}</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Items */}
              {selectedOrder.items && selectedOrder.items.length > 0 && (
                <div>
                  <p className="text-sm font-semibold text-gray-600 mb-2">Items</p>
                  <div className="space-y-1">
                    {selectedOrder.items.map((item, i) => (
                      <div key={i} className="flex justify-between text-sm">
                        <span className="text-gray-600">
                          {item.name} × {item.quantity}
                        </span>
                        <span>₹{formatPrice(item.price)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {selectedOrder.estimated_delivery && (
                <div className="mt-4 bg-green-50 rounded-xl p-3 text-sm text-green-700">
                  📦 Estimated delivery: {selectedOrder.estimated_delivery}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
