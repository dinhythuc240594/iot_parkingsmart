
LIMIT = 25;
PAGE = 1;

const request_history = async (page, limit) => {
    const response = await fetch(`/admin/history?page=${page}&limit=${limit}`);
    const data = await response.json();
    return data;
}

const render_history = (data) => {
    const history_container = document.getElementById('history-container');
    history_container.innerHTML = '';
    var history = data.history;
    var html = ``;
        html += `<table  class="table table-bordered table-striped">`;
        html += `<thead class="table-light">`;
        html += `<tr>`;
        html += `<th>#</th>`;
        html += `<th>${MyLang.getMsg('CARD_UID')}</th>`;
        html += `<th>${MyLang.getMsg('LICENSE_PLATE')}</th>`;
        // html += `<th>${MyLang.getMsg('SLOT_ID')}</th>`;
        html += `<th>${MyLang.getMsg('ENTRY_TIME')}</th>`;
        html += `<th>${MyLang.getMsg('EXIT_TIME')}</th>`;
        html += `<th>${MyLang.getMsg('TOTAL_FEE')}</th>`;
        html += `<th>${MyLang.getMsg('STATUS')}</th>`;
        html += `</tr>`;
        html += `</thead>`;
        html += `<tbody>`;
        history.forEach((record, index) => {
            html += `<tr class="${!record.exit_time ? 'table-warning' : ''}">`;
            html += `<td>${index + 1}</td>`;
            html += `<td><code>${record.card_uid}</code></td>`;
            html += `<td><strong>${record.license_plate}</strong></td>`;
            // html += `<td>${record.slot_id}</td>`;
            html += `<td>${record.entry_time ? record.entry_time : ''}</td>`;
            html += `<td>${record.exit_time ? record.exit_time : '-'}</td>`;
            html += `<td>${record.total_fee ? record.total_fee.toLocaleString() : '0'}</td>`;
            html += `<td>`;
            if (record.exit_time) {
                html += `<span class="badge bg-success">${MyLang.getMsg('EXITED')}</span>`;
            } else {
                html += `<span class="badge bg-warning text-dark">${MyLang.getMsg('PARKED')}</span>`;
            }
            html += `</td>`;
            html += `</tr>`;
        });
        html += `</tbody>`;
        html += `</table>`;

        var total_items = data.total_items;
        var total_pages = Math.ceil(total_items / LIMIT);
        html += `<nav aria-label="Page navigation">`;
        html += `<ul class="pagination justify-content-center">`;
        for (let i = 1; i <= total_pages; i++) {
            html += `<li class="page-item ${i === data.page ? 'active' : ''}">`;
            html += `<a class="page-link" href="#" onclick="load_history(${i}, ${LIMIT})">${i}</a>`;
            html += `</li>`;
        }

    history_container.innerHTML = html;
}

const load_history = async (page, limit) => {
    const data = await request_history(page, limit);
    render_history(data);
}

document.addEventListener('DOMContentLoaded', () => {
    load_history(PAGE, LIMIT);
});