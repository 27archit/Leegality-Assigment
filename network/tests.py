import json

from rest_framework.test import APITestCase


class NetworkApiTests(APITestCase):
    def _create_node(self, name: str):
        return self.client.post(
            "/nodes",
            data=json.dumps({"name": name}),
            content_type="application/json",
        )

    def _create_edge(self, source: str, destination: str, latency: float):
        return self.client.post(
            "/edges",
            data=json.dumps(
                {"source": source, "destination": destination, "latency": latency}
            ),
            content_type="application/json",
        )

    def test_create_node_and_reject_duplicate(self) -> None:
        response = self._create_node("ServerA")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["name"], "ServerA")

        duplicate = self._create_node("ServerA")
        self.assertEqual(duplicate.status_code, 400)
        self.assertEqual(
            duplicate.json()["error"],
            "A node named 'ServerA' already exists.",
        )

    def test_create_edge_and_get_shortest_route(self) -> None:
        for node in ("ServerA", "ServerB", "ServerD"):
            self._create_node(node)

        self._create_edge("ServerA", "ServerB", 12.5)
        self._create_edge("ServerB", "ServerD", 10.9)

        response = self.client.post(
            "/routes/shortest",
            data=json.dumps({"source": "ServerA", "destination": "ServerD"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "total_latency": 23.4,
                "path": ["ServerA", "ServerB", "ServerD"],
            },
        )

    def test_shortest_route_returns_404_when_no_path_exists(self) -> None:
        for node in ("ServerA", "ServerB"):
            self._create_node(node)

        response = self.client.post(
            "/routes/shortest",
            data=json.dumps({"source": "ServerA", "destination": "ServerB"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["error"],
            "No path exists between ServerA and ServerB",
        )

    def test_route_lookup_returns_400_when_nodes_do_not_exist(self) -> None:
        self._create_node("ServerA")

        response = self.client.post(
            "/routes/shortest",
            data=json.dumps({"source": "ServerA", "destination": "ServerZ"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["error"],
            "Route lookup failed because 'ServerA' or 'ServerZ' does not exist.",
        )

    def test_validation_error_messages_are_clear(self) -> None:
        node_response = self.client.post(
            "/nodes",
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(node_response.status_code, 400)
        self.assertEqual(node_response.json()["error"], "The 'name' field is required.")
        self.assertEqual(node_response.json()["field"], "name")

        edge_response = self.client.post(
            "/edges",
            data=json.dumps({"source": "ServerA", "destination": "ServerB", "latency": 0}),
            content_type="application/json",
        )
        self.assertEqual(edge_response.status_code, 400)
        self.assertEqual(edge_response.json()["error"], "Latency must be greater than 0 milliseconds.")
        self.assertEqual(edge_response.json()["field"], "latency")

        history_response = self.client.get("/routes/history", {"limit": 0})
        self.assertEqual(history_response.status_code, 400)
        self.assertEqual(
            history_response.json()["error"],
            "The 'limit' query parameter must be greater than 0.",
        )

    def test_route_history_filtering(self) -> None:
        for node in ("ServerA", "ServerB", "ServerC"):
            self._create_node(node)

        self._create_edge("ServerA", "ServerB", 5.0)
        self._create_edge("ServerB", "ServerC", 7.5)

        self.client.post(
            "/routes/shortest",
            data=json.dumps({"source": "ServerA", "destination": "ServerC"}),
            content_type="application/json",
        )

        history = self.client.get("/routes/history", {"source": "ServerA", "limit": 10})
        self.assertEqual(history.status_code, 200)
        records = history.json()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["path"], ["ServerA", "ServerB", "ServerC"])

    def test_list_nodes_and_edges_returns_created_resources(self) -> None:
        self._create_node("ServerA")
        self._create_node("ServerB")
        self._create_edge("ServerA", "ServerB", 12.5)

        nodes_response = self.client.get("/nodes")
        edges_response = self.client.get("/edges")

        self.assertEqual(nodes_response.status_code, 200)
        self.assertEqual(
            nodes_response.json(),
            [
                {"id": 1, "name": "ServerA"},
                {"id": 2, "name": "ServerB"},
            ],
        )
        self.assertEqual(edges_response.status_code, 200)
        self.assertEqual(
            edges_response.json(),
            [
                {
                    "id": 1,
                    "source": "ServerA",
                    "destination": "ServerB",
                    "latency": 12.5,
                }
            ],
        )

    def test_duplicate_edge_is_rejected_with_clear_message(self) -> None:
        self._create_node("ServerA")
        self._create_node("ServerB")
        self._create_edge("ServerA", "ServerB", 5.0)

        duplicate = self._create_edge("ServerA", "ServerB", 5.0)

        self.assertEqual(duplicate.status_code, 400)
        self.assertEqual(
            duplicate.json()["error"],
            "An edge from 'ServerA' to 'ServerB' already exists.",
        )

    def test_delete_node_and_edge_not_found_responses_are_clear(self) -> None:
        node_response = self.client.delete("/nodes/999")
        edge_response = self.client.delete("/edges/999")

        self.assertEqual(node_response.status_code, 404)
        self.assertEqual(node_response.json()["error"], "Node with id 999 was not found.")
        self.assertEqual(edge_response.status_code, 404)
        self.assertEqual(edge_response.json()["error"], "Edge with id 999 was not found.")

    def test_delete_existing_node_and_edge_returns_204(self) -> None:
        self._create_node("ServerA")
        self._create_node("ServerB")
        self._create_edge("ServerA", "ServerB", 8.0)

        edge_delete = self.client.delete("/edges/1")
        node_delete = self.client.delete("/nodes/1")

        self.assertEqual(edge_delete.status_code, 204)
        self.assertEqual(node_delete.status_code, 204)

    def test_create_edge_requires_existing_nodes(self) -> None:
        self._create_node("ServerA")

        response = self._create_edge("ServerA", "ServerB", 10.0)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["error"],
            "Cannot create edge because source 'ServerA' or destination 'ServerB' does not exist.",
        )

    def test_route_history_rejects_invalid_date_filters(self) -> None:
        invalid_from = self.client.get("/routes/history", {"date_from": "not-a-date"})
        invalid_to = self.client.get("/routes/history", {"date_to": "2026-99-99T00:00:00Z"})

        self.assertEqual(invalid_from.status_code, 400)
        self.assertEqual(
            invalid_from.json()["error"],
            "The 'date_from' query parameter must be a valid ISO-8601 timestamp.",
        )
        self.assertEqual(invalid_to.status_code, 400)
        self.assertEqual(
            invalid_to.json()["error"],
            "The 'date_to' query parameter must be a valid ISO-8601 timestamp.",
        )

    def test_route_history_rejects_non_integer_limit(self) -> None:
        response = self.client.get("/routes/history", {"limit": "ten"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["error"],
            "The 'limit' query parameter must be a whole number.",
        )

    def test_health_endpoint_returns_ok(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
