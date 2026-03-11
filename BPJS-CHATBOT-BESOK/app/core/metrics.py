from prometheus_client import Counter

chat_requests_total = Counter('bpjs_chat_requests_total', 'Total chat requests')
appointment_created_total = Counter('bpjs_appointments_created_total', 'Total appointments created')
appointment_cancelled_total = Counter('bpjs_appointments_cancelled_total', 'Total appointments cancelled')
appointment_rescheduled_total = Counter('bpjs_appointments_rescheduled_total', 'Total appointments rescheduled')
