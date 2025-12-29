from shop.models import Order
from shop.serializers import OrderSerializer
import json

# Get order ID 6 (the latest one)
order = Order.objects.get(order_id=6)
print(f"Database stored time (UTC): {order.created_at}")

# Serialize it
serializer = OrderSerializer(order)
data = serializer.data

print("\n=== API RESPONSE ===")
print(f"created_at: {data['created_at']}")
print(f"created_date: {data['created_date']}")
print(f"created_time: {data['created_time']}")
print(f"\nExpected Karachi time: 10:09 PM")
print(f"Actual returned time: {data['created_time']}")