from django.urls import path

from network.views import (
    EdgeDetailAPIView,
    EdgesAPIView,
    HealthAPIView,
    NodeDetailAPIView,
    NodesAPIView,
    RouteHistoryAPIView,
    ShortestRouteAPIView,
)


urlpatterns = [
    path("health", HealthAPIView.as_view(), name="health"),
    path("nodes", NodesAPIView.as_view(), name="nodes"),
    path("nodes/<int:node_id>", NodeDetailAPIView.as_view(), name="delete-node"),
    path("edges", EdgesAPIView.as_view(), name="edges"),
    path("edges/<int:edge_id>", EdgeDetailAPIView.as_view(), name="delete-edge"),
    path("routes/shortest", ShortestRouteAPIView.as_view(), name="shortest-route"),
    path("routes/history", RouteHistoryAPIView.as_view(), name="route-history"),
]
