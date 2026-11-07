#pragma once
#import <Foundation/Foundation.h>
#import <CoreFoundation/CoreFoundation.h>
// Commit native IME text atomically at the UI boundary. Never silently replace
// unrepresentable characters or inject control characters into game commands.
inline NSData* RFEncodeTouchText(NSString* text, uint32_t codepage) {
  if (!text.length || text.length > 128 || (codepage != 936 && codepage != 1252)) return nil;
  if ([text rangeOfCharacterFromSet:NSCharacterSet.controlCharacterSet].location != NSNotFound) return nil;
  CFStringEncoding cf = CFStringConvertWindowsCodepageToEncoding(codepage);
  if (cf == kCFStringEncodingInvalidId) return nil;
  NSData* data = [text dataUsingEncoding:CFStringConvertEncodingToNSStringEncoding(cf) allowLossyConversion:NO];
  return data.length && data.length <= 256 ? data : nil;
}
// TFT's original chat editor limit is 127 encoded bytes (not Unicode length).
// Keep the generic insertion limit for profile/save fields above unchanged.
inline NSData* RFEncodeTouchChatText(NSString* text, uint32_t codepage) {
  NSData* data = RFEncodeTouchText(text, codepage);
  return data.length && data.length <= 127 ? data : nil;
}
