from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from network.algorithms import find_shortest_path
from network.helpers import (
    bad_request_response,
    not_found_response,
    parse_iso_datetime_param,
    parse_limit,
    validation_error_response,
)
from network.models import Edge, Node, RouteHistory
from network.serializers import (
    EdgeCreateSerializer,
    EdgeSerializer,
    NodeCreateSerializer,
    NodeSerializer,
    RouteHistorySerializer,
    RouteQuerySerializer,
)


class NodesAPIView(APIView):
    def get(self, _request):
        nodes = Node.objects.order_by("id")
        return Response(NodeSerializer(nodes, many=True).data)

    def post(self, request):
        serializer = NodeCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return validation_error_response(serializer)

        name = serializer.validated_data["name"].strip()
        if Node.objects.filter(name=name).exists():
            return bad_request_response(f"A node named '{name}' already exists.", field="name")

        node = Node.objects.create(name=name)
        return Response(NodeSerializer(node).data, status=status.HTTP_201_CREATED)


class NodeDetailAPIView(APIView):
    def delete(self, _request, node_id: int):
        deleted, _details = Node.objects.filter(id=node_id).delete()
        if not deleted:
            return not_found_response(f"Node with id {node_id} was not found.")
        return Response(status=status.HTTP_204_NO_CONTENT)


class EdgesAPIView(APIView):
    def get(self, _request):
        edges = Edge.objects.select_related("source", "destination").order_by("id")
        return Response(EdgeSerializer(edges, many=True).data)

    def post(self, request):
        serializer = EdgeCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return validation_error_response(serializer)

        source_name = serializer.validated_data["source"].strip()
        destination_name = serializer.validated_data["destination"].strip()
        latency = serializer.validated_data["latency"]

        source = Node.objects.filter(name=source_name).first()
        destination = Node.objects.filter(name=destination_name).first()
        if not source or not destination:
            return bad_request_response(
                f"Cannot create edge because source '{source_name}' or destination "
                f"'{destination_name}' does not exist."
            )

        if Edge.objects.filter(source=source, destination=destination).exists():
            return bad_request_response(
                f"An edge from '{source_name}' to '{destination_name}' already exists."
            )

        edge = Edge.objects.create(source=source, destination=destination, latency=latency)
        return Response(EdgeSerializer(edge).data, status=status.HTTP_201_CREATED)


class EdgeDetailAPIView(APIView):
    def delete(self, _request, edge_id: int):
        deleted, _details = Edge.objects.filter(id=edge_id).delete()
        if not deleted:
            return not_found_response(f"Edge with id {edge_id} was not found.")
        return Response(status=status.HTTP_204_NO_CONTENT)


class ShortestRouteAPIView(APIView):
    def post(self, request):
        serializer = RouteQuerySerializer(data=request.data)
        if not serializer.is_valid():
            return validation_error_response(serializer)

        source_name = serializer.validated_data["source"].strip()
        destination_name = serializer.validated_data["destination"].strip()

        if not Node.objects.filter(name=source_name).exists() or not Node.objects.filter(
            name=destination_name
        ).exists():
            return bad_request_response(
                f"Route lookup failed because '{source_name}' or '{destination_name}' does not exist."
            )

        result = find_shortest_path(source_name, destination_name)
        if result is None:
            return not_found_response(f"No path exists between {source_name} and {destination_name}")

        total_latency, path = result
        RouteHistory.objects.create(
            source=source_name,
            destination=destination_name,
            total_latency=total_latency,
            path=path,
        )
        return Response({"total_latency": total_latency, "path": path}, status=status.HTTP_200_OK)


class RouteHistoryAPIView(APIView):
    def get(self, request):
        source = request.query_params.get("source")
        destination = request.query_params.get("destination")
        limit = request.query_params.get("limit")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")

        queryset = RouteHistory.objects.order_by("-created_at")

        if source:
            queryset = queryset.filter(source=source)
        if destination:
            queryset = queryset.filter(destination=destination)

        parsed_from, date_from_error = parse_iso_datetime_param(date_from, "date_from")
        if date_from_error:
            return date_from_error
        if parsed_from:
            queryset = queryset.filter(created_at__gte=parsed_from)

        parsed_to, date_to_error = parse_iso_datetime_param(date_to, "date_to")
        if date_to_error:
            return date_to_error
        if parsed_to:
            queryset = queryset.filter(created_at__lte=parsed_to)

        parsed_limit, limit_error = parse_limit(limit)
        if limit_error:
            return limit_error
        if parsed_limit is not None:
            queryset = queryset[:parsed_limit]

        return Response(RouteHistorySerializer(queryset, many=True).data)


class HealthAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, _request):
        return Response({"status": "ok"})
