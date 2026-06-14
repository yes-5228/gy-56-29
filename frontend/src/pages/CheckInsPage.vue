<template>
  <section class="page-stack">
    <div class="metrics-row">
      <div class="metric-card">
        <p>待签到</p>
        <strong>{{ pendingCount }}</strong>
        <span>今日出行</span>
      </div>
      <div class="metric-card">
        <p>已到达</p>
        <strong>{{ arrivedCount }}</strong>
        <span>实际到达 {{ totalActualArrivals }} 人</span>
      </div>
      <div class="metric-card">
        <p>未到达</p>
        <strong>{{ notArrivedCount }}</strong>
        <span>请关注未到原因</span>
      </div>
    </div>

    <div class="table-panel">
      <div class="panel-head">
        <div>
          <p class="eyebrow">Attendance</p>
          <h3>出行签到</h3>
        </div>
        <div class="filter-row">
          <select v-model="filterRoute" @change="onFilterChange">
            <option value="">全部线路</option>
            <option v-for="route in routes" :key="route.id" :value="route.id">
              {{ route.title }}
            </option>
          </select>
          <select v-model="filterStatus" @change="onFilterChange">
            <option value="">全部状态</option>
            <option value="pending">待签到</option>
            <option value="arrived">已到达</option>
            <option value="not_arrived">未到达</option>
          </select>
        </div>
      </div>

      <div v-if="filteredBookings.length === 0" class="state">暂无签到数据</div>

      <div v-else class="checkin-list">
        <article v-for="booking in filteredBookings" :key="booking.id" class="checkin-item">
          <div class="checkin-main">
            <div>
              <h4>
                {{ booking.contact_name }}
                <span class="party-tag">{{ booking.party_size }} 人</span>
              </h4>
              <p>{{ booking.route_title }} / {{ booking.travel_date }}</p>
              <p class="phone">{{ booking.phone }}</p>
            </div>
          </div>

          <div v-if="!booking.check_in_status" class="checkin-actions">
            <button
              class="btn-arrived"
              type="button"
              @click="markArrived(booking)"
            >
              已到达
            </button>
            <button
              class="btn-not-arrived"
              type="button"
              @click="openNotArrived(booking)"
            >
              未到达
            </button>
          </div>

          <div v-else class="checkin-status">
            <span
              class="tag"
              :class="{
                'tag-arrived': booking.check_in_status === 'arrived',
                'tag-not-arrived': booking.check_in_status === 'not_arrived',
              }"
            >
              {{ booking.check_in_status_label }}
            </span>
            <div v-if="booking.check_in_status === 'arrived'" class="checkin-detail">
              实到 {{ getCheckIn(booking.id)?.actual_arrivals || booking.party_size }} 人
            </div>
            <div v-if="booking.check_in_status === 'not_arrived'" class="checkin-detail">
              <span>原因：{{ getCheckIn(booking.id)?.no_show_reason_label }}</span>
              <span v-if="getCheckIn(booking.id)?.no_show_detail">
                · {{ getCheckIn(booking.id)?.no_show_detail }}
              </span>
            </div>
            <button class="btn-edit" type="button" @click="editCheckIn(booking)">
              修改
            </button>
          </div>
        </article>
      </div>
    </div>

    <div v-if="showModal" class="modal-backdrop" @click.self="closeModal">
      <div class="modal">
        <div class="modal-head">
          <h3>{{ isEdit ? '修改签到' : '未到达登记' }}</h3>
          <button type="button" class="modal-close" @click="closeModal">×</button>
        </div>

        <div class="modal-body">
          <p class="modal-info">
            <strong>{{ currentBooking?.contact_name }}</strong>
            · {{ currentBooking?.route_title }}
            · {{ currentBooking?.party_size }} 人
          </p>

          <label v-if="isEdit">
            签到状态
            <select v-model="checkinForm.status">
              <option value="arrived">已到达</option>
              <option value="not_arrived">未到达</option>
            </select>
          </label>

          <label v-if="checkinForm.status === 'arrived'">
            实际到达人数
            <input
              v-model.number="checkinForm.actual_arrivals"
              type="number"
              min="0"
              :max="currentBooking?.party_size || 99"
            />
          </label>

          <template v-if="checkinForm.status === 'not_arrived'">
            <label>
              未到原因
              <select v-model="checkinForm.no_show_reason">
                <option value="">请选择</option>
                <option value="illness">身体不适</option>
                <option value="traffic">交通延误</option>
                <option value="personal">个人原因</option>
                <option value="other">其他原因</option>
              </select>
            </label>
            <label>
              原因详情
              <textarea v-model="checkinForm.no_show_detail" rows="2"></textarea>
            </label>
          </template>

          <label>
            备注
            <textarea v-model="checkinForm.remark" rows="2"></textarea>
          </label>
        </div>

        <div class="modal-foot">
          <button type="button" class="btn-cancel" @click="closeModal">取消</button>
          <button type="button" class="btn-confirm" @click="submitCheckIn">确认</button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, reactive, ref } from "vue";
import { travelApi } from "../api/travel";

const props = defineProps({
  routes: { type: Array, required: true },
  bookings: { type: Array, required: true },
  checkIns: { type: Array, required: true },
});

const emit = defineEmits(["checkin-updated"]);

const filterRoute = ref("");
const filterStatus = ref("");
const showModal = ref(false);
const isEdit = ref(false);
const currentBooking = ref(null);

const checkinForm = reactive({
  status: "not_arrived",
  actual_arrivals: 0,
  no_show_reason: "",
  no_show_detail: "",
  remark: "",
});

const filteredBookings = computed(() => {
  return props.bookings.filter((b) => {
    if (b.status === "cancelled") return false;
    if (filterRoute.value && String(b.route) !== String(filterRoute.value)) return false;
    const ciStatus = b.check_in_status || "pending";
    if (filterStatus.value && ciStatus !== filterStatus.value) return false;
    return true;
  });
});

const pendingCount = computed(
  () => props.bookings.filter((b) => b.status !== "cancelled" && !b.check_in_status).length
);

const arrivedCount = computed(
  () => props.bookings.filter((b) => b.check_in_status === "arrived").length
);

const notArrivedCount = computed(
  () => props.bookings.filter((b) => b.check_in_status === "not_arrived").length
);

const totalActualArrivals = computed(() =>
  props.checkIns.reduce((sum, ci) => sum + (ci.actual_arrivals || 0), 0)
);

function onFilterChange() {}

function getCheckIn(bookingId) {
  return props.checkIns.find((ci) => ci.booking === bookingId);
}

function resetForm() {
  checkinForm.status = "not_arrived";
  checkinForm.actual_arrivals = 0;
  checkinForm.no_show_reason = "";
  checkinForm.no_show_detail = "";
  checkinForm.remark = "";
}

async function markArrived(booking) {
  const checkIn = {
    booking: booking.id,
    status: "arrived",
    actual_arrivals: booking.party_size,
  };
  await submitSingle(checkIn);
}

function openNotArrived(booking) {
  isEdit.value = false;
  currentBooking.value = booking;
  resetForm();
  checkinForm.status = "not_arrived";
  showModal.value = true;
}

function editCheckIn(booking) {
  isEdit.value = true;
  currentBooking.value = booking;
  const existing = getCheckIn(booking.id);
  if (existing) {
    checkinForm.status = existing.status;
    checkinForm.actual_arrivals = existing.actual_arrivals;
    checkinForm.no_show_reason = existing.no_show_reason;
    checkinForm.no_show_detail = existing.no_show_detail;
    checkinForm.remark = existing.remark;
  }
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
  currentBooking.value = null;
  resetForm();
}

async function submitSingle(checkIn) {
  await travelApi.batchCheckIn([checkIn]);
  emit("checkin-updated");
}

async function submitCheckIn() {
  if (checkinForm.status === "not_arrived" && !checkinForm.no_show_reason) {
    alert("请选择未到原因");
    return;
  }
  const payload = {
    booking: currentBooking.value.id,
    status: checkinForm.status,
    actual_arrivals: checkinForm.status === "arrived" ? checkinForm.actual_arrivals : 0,
    no_show_reason: checkinForm.status === "not_arrived" ? checkinForm.no_show_reason : "",
    no_show_detail: checkinForm.status === "not_arrived" ? checkinForm.no_show_detail : "",
    remark: checkinForm.remark,
  };
  await submitSingle(payload);
  closeModal();
}
</script>

<style scoped>
.filter-row {
  display: flex;
  gap: 10px;
}

.filter-row select {
  width: 160px;
}

.checkin-list {
  display: grid;
  gap: 10px;
  margin-top: 16px;
}

.checkin-item {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 16px;
  align-items: center;
  padding: 16px 0;
  border-top: 1px solid #edf2f7;
}

.checkin-item h4 {
  margin: 0 0 4px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.party-tag {
  display: inline-block;
  background: #f5f7fa;
  color: #65717f;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.checkin-item p {
  margin: 2px 0;
  color: #65717f;
}

.phone {
  font-size: 13px;
  color: #90a4ae !important;
}

.checkin-actions {
  display: flex;
  gap: 8px;
}

.btn-arrived,
.btn-not-arrived,
.btn-edit {
  border: 0;
  border-radius: 8px;
  min-height: 36px;
  padding: 0 14px;
  font-weight: 600;
  font-size: 13px;
}

.btn-arrived {
  background: #0f766e;
  color: white;
}

.btn-not-arrived {
  background: #dc2626;
  color: white;
}

.btn-edit {
  background: #f5f7fa;
  color: #415063;
}

.checkin-status {
  display: grid;
  gap: 6px;
  text-align: right;
  justify-items: end;
}

.tag-arrived {
  background: #e7f2ef;
  color: #0f766e;
}

.tag-not-arrived {
  background: #fee2e2;
  color: #b42318;
}

.checkin-detail {
  font-size: 13px;
  color: #65717f;
}

.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(23, 32, 42, 0.5);
  display: grid;
  place-items: center;
  z-index: 100;
}

.modal {
  background: white;
  border-radius: 12px;
  width: 460px;
  max-width: calc(100vw - 32px);
  max-height: 90vh;
  overflow: auto;
}

.modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 20px;
  border-bottom: 1px solid #edf2f7;
}

.modal-head h3 {
  margin: 0;
}

.modal-close {
  border: 0;
  background: transparent;
  font-size: 24px;
  color: #78909c;
  cursor: pointer;
  line-height: 1;
}

.modal-body {
  padding: 20px;
  display: grid;
  gap: 14px;
}

.modal-info {
  margin: 0;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  color: #415063;
  font-size: 14px;
}

.modal-foot {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 16px 20px;
  border-top: 1px solid #edf2f7;
}

.btn-cancel,
.btn-confirm {
  border: 0;
  border-radius: 8px;
  min-height: 38px;
  padding: 0 18px;
  font-weight: 600;
}

.btn-cancel {
  background: #f5f7fa;
  color: #415063;
}

.btn-confirm {
  background: #0f766e;
  color: white;
}
</style>
