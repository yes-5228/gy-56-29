import { get, post, put, del } from "./http";

export const travelApi = {
  getAttractions: () => get("/attractions/"),
  getRoutes: () => get("/routes/"),
  getBookings: () => get("/bookings/"),
  getNotices: () => get("/notifications/"),
  createBooking: (payload) => post("/bookings/", payload),
  getCheckIns: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return get(`/bookings/check-ins/${query ? `?${query}` : ""}`);
  },
  createCheckIn: (payload) => post("/bookings/check-ins/", payload),
  updateCheckIn: (id, payload) => put(`/bookings/check-ins/${id}/`, payload),
  deleteCheckIn: (id) => del(`/bookings/check-ins/${id}/`),
  batchCheckIn: (items) => post("/bookings/check-ins/batch-create/", { items }),
};
