'use strict'

function csvCell(value) {
  let text = value instanceof Date ? value.toISOString() : String(value ?? '')
  if (/^[\s\uFEFF]*[=+\-@]|^[\t\r\n]/.test(text)) text = "'" + text
  return '"' + text.replace(/"/g, '""') + '"'
}
function bookingCsv(rows) {
  const fields = ['booking_id','centre_name','room_name','status','start_time','end_time','attendees']
  return [fields.join(','), ...rows.map(row => fields.map(key => csvCell(row[key])).join(','))].join('\r\n') + '\r\n'
}
async function sendNextNotice(pool, transporter, from) {
  const client = await pool.connect()
  try {
    await client.query('BEGIN')
    const result = await client.query(`
      SELECT n.notification_id,n.notification_type,n.booking_id,u.email,r.room_name,b.start_time,b.end_time
      FROM notifications n JOIN users u ON u.user_id=n.user_id
      JOIN bookings b ON b.booking_id=n.booking_id JOIN rooms r ON r.room_id=b.room_id
      WHERE n.delivery_status='QUEUED' AND lower(u.email) NOT LIKE '%@mccbs.example'
      ORDER BY n.notification_id LIMIT 1 FOR UPDATE OF n SKIP LOCKED`)
    if (!result.rowCount) { await client.query('COMMIT'); return false }
    const row = result.rows[0]
    const labels = {REQUEST_RECEIVED:'Request received', APPROVED:'Booking approved', REJECTED:'Booking rejected', CANCELLED:'Booking cancelled'}
    let status = 'SENT'
    try {
      await transporter.sendMail({
        from, to:row.email, subject:'MCCBS | ' + labels[row.notification_type],
        text:labels[row.notification_type] + '\nBooking: ' + row.booking_id + '\nRoom: ' + row.room_name +
          '\nStart (UTC): ' + new Date(row.start_time).toISOString() + '\nEnd (UTC): ' + new Date(row.end_time).toISOString() +
          '\nSign in to MCCBS for current booking information.'
      })
    } catch (_) { status = 'FAILED' }
    await client.query(`UPDATE notifications SET delivery_status=$2,sent_at=CASE WHEN $2='SENT' THEN NOW() ELSE NULL END WHERE notification_id=$1`,[row.notification_id,status])
    await client.query('COMMIT')
    return true
  } catch (error) {
    await client.query('ROLLBACK')
    throw error
  } finally { client.release() }
}
module.exports = { csvCell, bookingCsv, sendNextNotice }
