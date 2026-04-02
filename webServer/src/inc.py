DEV_MODE = False

if DEV_MODE:
    DATABASE_URL = 'mysql+pymysql://root:BoiNgocNe@Localhost:3306/protues'
else:
    DATABASE_URL = 'mysql+pymysql://root:123456789@Localhost:3306/protues'

TIMEZONE = 'Asia/Ho_Chi_Minh'