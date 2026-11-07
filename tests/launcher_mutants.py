"""Focused launcher gates; imported by the common mutation registry."""
LAUNCHER_TESTS={'ios-launcher-zip':'test_ios_launcher_zip.py','ios-launcher-upload':'test_ios_launcher_upload.py'}
LAUNCHER_MUTANTS=[
 dict(id='IOS-ZIP1',milestone='IOS',area='launcher ZIP CRC',file='platform/ios/game/GameZipImport.h',test='ios-launcher-zip',fault='accept corrupted payload',old='crc!=item.crc',new='false',expect='corrupt'),
 dict(id='IOS-ZIP2',milestone='IOS',area='launcher ZIP size budget',file='platform/ios/game/GameZipImport.h',test='ios-launcher-zip',fault='remove expanded size budget',old='if(plain>limit-total)',new='if(false)',expect='bomb'),
 dict(id='IOS-ZIP3',milestone='IOS',area='launcher ZIP traversal',file='platform/ios/game/GameZipImport.h',test='ios-launcher-zip',fault='permit parent path',old='part==".."||',new='',expect='traversal'),
 dict(id='IOS-LAN1',milestone='IOS',area='launcher upload budget',file='platform/ios/game/LauncherUpload.h',test='ios-launcher-upload',fault='accept oversized request',old='bytes>maxBytes',new='false',expect='upload-size'),
 dict(id='IOS-LAN2',milestone='IOS',area='launcher upload token',file='platform/ios/game/LauncherUpload.h',test='ios-launcher-upload',fault='accept wrong route',old='header.starts_with("POST "+route+" HTTP/1.1\\r\\n")',new='header.starts_with("POST ")',expect='upload-route'),
]
