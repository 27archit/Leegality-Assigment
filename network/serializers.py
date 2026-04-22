from rest_framework import serializers

from network.models import Edge, Node, RouteHistory


class NodeCreateSerializer(serializers.Serializer):
    name = serializers.CharField(
        allow_blank=False,
        max_length=100,
        trim_whitespace=True,
        error_messages={
            "required": "The 'name' field is required.",
            "blank": "The node name cannot be empty.",
            "max_length": "The node name must be 100 characters or fewer.",
        },
    )


class NodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Node
        fields = ["id", "name"]


class EdgeCreateSerializer(serializers.Serializer):
    source = serializers.CharField(
        allow_blank=False,
        max_length=100,
        trim_whitespace=True,
        error_messages={
            "required": "The 'source' field is required.",
            "blank": "The source node name cannot be empty.",
            "max_length": "The source node name must be 100 characters or fewer.",
        },
    )
    destination = serializers.CharField(
        allow_blank=False,
        max_length=100,
        trim_whitespace=True,
        error_messages={
            "required": "The 'destination' field is required.",
            "blank": "The destination node name cannot be empty.",
            "max_length": "The destination node name must be 100 characters or fewer.",
        },
    )
    latency = serializers.FloatField(
        error_messages={
            "required": "The 'latency' field is required.",
            "invalid": "Latency must be a valid number.",
        }
    )

    def validate_latency(self, value: float) -> float:
        if value <= 0:
            raise serializers.ValidationError("Latency must be greater than 0 milliseconds.")
        return value


class EdgeSerializer(serializers.ModelSerializer):
    source = serializers.CharField(source="source.name")
    destination = serializers.CharField(source="destination.name")

    class Meta:
        model = Edge
        fields = ["id", "source", "destination", "latency"]


class RouteQuerySerializer(serializers.Serializer):
    source = serializers.CharField(
        allow_blank=False,
        max_length=100,
        trim_whitespace=True,
        error_messages={
            "required": "The 'source' field is required.",
            "blank": "The source node name cannot be empty.",
            "max_length": "The source node name must be 100 characters or fewer.",
        },
    )
    destination = serializers.CharField(
        allow_blank=False,
        max_length=100,
        trim_whitespace=True,
        error_messages={
            "required": "The 'destination' field is required.",
            "blank": "The destination node name cannot be empty.",
            "max_length": "The destination node name must be 100 characters or fewer.",
        },
    )


class RouteHistorySerializer(serializers.ModelSerializer):
    created_at = serializers.SerializerMethodField()

    class Meta:
        model = RouteHistory
        fields = ["id", "source", "destination", "total_latency", "path", "created_at"]

    def get_created_at(self, obj: RouteHistory) -> str:
        return obj.created_at.strftime("%Y-%m-%dT%H:%M:%SZ")
