import http from "k6/http";
import { check, sleep } from "k6";

const BASE = __ENV.BASE_URL || "http://localhost:8000";

export const options = {
  scenarios: {
    browse: {
      executor: "ramping-vus",
      startVUs: 0,
      stages: [
        { duration: "30s", target: 50 },
        { duration: "1m", target: 200 },
        { duration: "30s", target: 0 },
      ],
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.01"],
    "http_req_duration{page:home}": ["p(95)<800"],
    "http_req_duration{page:seats}": ["p(95)<500"],
  },
};

export default function () {
  const home = http.get(`${BASE}/`, { tags: { page: "home" } });
  check(home, { "home 200": (r) => r.status === 200 });

  const events = http.get(`${BASE}/api/events`, { tags: { page: "api" } });
  check(events, { "events 200": (r) => r.status === 200 });
  const list = events.json();
  if (list.length) {
    const id = list[Math.floor(Math.random() * list.length)].id;
    const seats = http.get(`${BASE}/api/events/${id}/seats`, { tags: { page: "seats" } });
    check(seats, { "seats 200": (r) => r.status === 200 });
  }
  sleep(1);
}
