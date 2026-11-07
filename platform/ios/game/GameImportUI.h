#pragma once
#import <Foundation/Foundation.h>
#include <map>
#include <string>
// UIKit main thread, before guest startup. Pumps UIKit run loop while recovery
// UI is open; all filesystem preparation runs on one background worker.
bool RFPresentGameImport(NSURL* documents,NSURL* support,
  const std::map<std::string,std::string>& hashes,NSString* reason,bool activeDataVerified=false);
