#pragma once
#import <Foundation/Foundation.h>

// Private retained candidates only. Listing is advisory; import always performs
// the full fixed-input validation again before activation.
static inline NSArray<NSURL*>* RFImportRecoveryFolders(NSURL* staging,NSError** error) {
  NSArray<NSURL*>* entries=[NSFileManager.defaultManager contentsOfDirectoryAtURL:staging
    includingPropertiesForKeys:@[NSURLIsDirectoryKey,NSURLIsSymbolicLinkKey,NSURLContentModificationDateKey]
    options:0 error:error];
  if(!entries)return nil;
  NSMutableArray<NSURL*>* folders=[NSMutableArray array];
  for(NSURL* folder in entries){
    NSNumber* directory=nil;NSNumber* link=nil;
    if(![folder.lastPathComponent hasPrefix:@"import-"]||
       ![folder getResourceValue:&directory forKey:NSURLIsDirectoryKey error:nil]||
       ![folder getResourceValue:&link forKey:NSURLIsSymbolicLinkKey error:nil]||
       !directory.boolValue||link.boolValue)continue;
    [folders addObject:folder];
  }
  return [folders sortedArrayUsingComparator:^NSComparisonResult(NSURL* a,NSURL* b){
    NSDate* ad=nil;NSDate* bd=nil;
    [a getResourceValue:&ad forKey:NSURLContentModificationDateKey error:nil];
    [b getResourceValue:&bd forKey:NSURLContentModificationDateKey error:nil];
    NSComparisonResult date=[(bd?:NSDate.distantPast) compare:(ad?:NSDate.distantPast)];
    return date==NSOrderedSame?[a.lastPathComponent compare:b.lastPathComponent]:date;
  }];
}
static constexpr NSUInteger kRFRecoveryPageSize=12;
static inline NSArray<NSURL*>* RFImportRecoveryPage(NSArray<NSURL*>* folders,NSUInteger page){
  if(!folders.count||page>(folders.count-1)/kRFRecoveryPageSize)return @[];
  NSUInteger start=page*kRFRecoveryPageSize;
  return [folders subarrayWithRange:NSMakeRange(start,MIN(kRFRecoveryPageSize,folders.count-start))];
}
static inline NSString* RFImportRecoveryTitle(NSURL* folder,NSLocale* locale){
  NSDate* date=nil;[folder getResourceValue:&date forKey:NSURLContentModificationDateKey error:nil];
  NSDateFormatter* format=[NSDateFormatter new];format.locale=locale;
  format.dateFormat=@"yyyy-MM-dd HH:mm";
  // Keep the full unique directory identifier; a short UUID can collide.
  return [NSString stringWithFormat:@"%@ · %@",date?[format stringFromDate:date]:@"—",folder.lastPathComponent];
}
