
MyLang = {

    vi: {
         CARD_UID: 'UID Thẻ'
        ,LICENSE_PLATE: 'Biển số'
        ,SLOT_ID: 'Vị trí'
        ,ENTRY_TIME: 'Giờ vào'
        ,EXIT_TIME: 'Giờ ra'
        ,TOTAL_FEE: 'Tổng phí'
        ,STATUS: 'Trạng thái'
        ,PARKED: 'Đang gửi'
        ,EXITED: 'Đã ra'
    },

    en: {
         CARD_UID: 'Card UID'
        ,LICENSE_PLATE: 'License Plate'
        ,SLOT_ID: 'Slot ID'
        ,ENTRY_TIME: 'Entry Time'
        ,EXIT_TIME: 'Exit Time'
        ,TOTAL_FEE: 'Total Fee'
        ,STATUS: 'Status'
        ,PARKED: 'Parked'
        ,EXITED: 'Exited'
    },

    setSiteLang: function(site){
        langSite = site;
    },
    
    getMsg: function(msg){
        return MyLang[langSite][msg];
    }

}