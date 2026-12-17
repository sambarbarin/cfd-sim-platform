import http from "k6/http";
import { check } from "k6";

const BASE = __ENV.BASE_URL || "http://localhost:8000";

export const options = {
  stages: [
    { duration: "10s", target: 10 },
    { duration: "30s", target: 20 },
    { duration: "5s", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.005"],
    http_req_duration: ["p(95)<300"],
  },
};

export default function () {
  const side = Math.random() < 0.5 ? "BUY" : "SELL";
  const res = http.post(
    `${BASE}/orders`,
    JSON.stringify({ symbol: "EURUSD", side, quantity: "1" }),
    { headers: { "Content-Type": "application/json" } },
  );
  check(res, { "ordre créé": (r) => r.status === 201 });
}
