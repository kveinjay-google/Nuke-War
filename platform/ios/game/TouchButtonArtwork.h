#pragma once
#import <UIKit/UIKit.h>
#include <vector>
#include <cstdint>
#include <cstring>

// Four rows (Human/Orc/Night Elf/Undead), three independently painted
// components (travel well, thumb, nine-slice frame). One 6 MiB source, no
// per-frame raster allocation, and no growth with joystick displacement.
static UIImage* RFTouchChromeArtwork(NSInteger race,NSInteger part) {
  if(race<0||race>3||part<0||part>2)return nil;
  static UIImage* source;static NSMutableDictionary<NSNumber*,UIImage*>* components;
  static dispatch_once_t once;
  dispatch_once(&once, ^{
    NSString* path=[NSBundle.mainBundle pathForResource:@"TouchChrome-v3" ofType:@"png" inDirectory:@"TouchArt"];
    source=path?[UIImage imageWithContentsOfFile:path]:nil;
    if(source.CGImage&&(CGImageGetWidth(source.CGImage)!=1086||CGImageGetHeight(source.CGImage)!=1448))source=nil;
    components=[NSMutableDictionary new];
  });
  if(!source)return nil;
  NSNumber* key=@(race*3+part);UIImage* image=components[key];if(image)return image;
  CGImageRef crop=CGImageCreateWithImageInRect(source.CGImage,CGRectMake(part*362,race*362,362,362));
  if(!crop)return nil;image=[UIImage imageWithCGImage:crop scale:3 orientation:UIImageOrientationUp];CGImageRelease(crop);
  if(part==2){
    image=[image resizableImageWithCapInsets:UIEdgeInsetsMake(16,16,16,16) resizingMode:UIImageResizingModeStretch];
  }else{
    // The painted centers differ from the atlas grid centers. Translate each
    // source tile once at 1:1, preserving the visible diameter and the scale.
    static constexpr CGPoint centers[4][2]={
      {{193,190},{180,194}}, {{193,188},{180,192}},
      {{192,182},{177,184}}, {{193,177},{180,178}},
    };
    const CGPoint center=centers[race][part];
    UIGraphicsImageRendererFormat* format=[UIGraphicsImageRendererFormat preferredFormat];
    format.scale=1;format.opaque=NO;
    UIImage* centered=[[[UIGraphicsImageRenderer alloc]initWithSize:CGSizeMake(362,362) format:format]
      imageWithActions:^(UIGraphicsImageRendererContext* context){
        [image drawInRect:CGRectMake(181-center.x,181-center.y,362,362)];
      }];
    image=[UIImage imageWithCGImage:centered.CGImage scale:3 orientation:UIImageOrientationUp];
  }
  components[key]=image;return image;
}
// Draw fixed point-size caps with the entire painted ornament protected.
// A drawing view adds no hit-test children
// and preserves the popup's twelve command targets and their ordering.
@interface RFChromePanel:UIView { UIImage* _chromeSkin; }
@property(nonatomic) NSInteger chromeRace;
@end
@implementation RFChromePanel
- (instancetype)initWithFrame:(CGRect)frame {
  if((self=[super initWithFrame:frame])){
    _chromeRace=-1;self.opaque=NO;self.contentMode=UIViewContentModeRedraw;
  }
  return self;
}
- (void)setChromeRace:(NSInteger)race {
  if(_chromeRace==race)return;_chromeRace=race;
  // All painted corner ornaments fit inside 96 source pixels. Protect the
  // full ornament, not just the outer metal rim, from center stretching.
  _chromeSkin=[RFTouchChromeArtwork(race,2) resizableImageWithCapInsets:UIEdgeInsetsMake(32,32,32,32) resizingMode:UIImageResizingModeStretch];
  [self setNeedsDisplay];
}
- (void)drawRect:(CGRect)rect {
  UIImage* skin=_chromeSkin;
  [skin drawInRect:self.bounds];
}
@end
static void RFApplyTouchChrome(UIView* view,NSInteger race) {
  if([view isKindOfClass:RFChromePanel.class])((RFChromePanel*)view).chromeRace=race;
}

// Semantic order is shared by the four original 6x6 sheets. Runtime TFT race
// indices are Human, Orc, Night Elf, Undead (not alphabetical order).
static NSInteger RFTouchBadgeIndex(NSString* ident) {
  static NSDictionary<NSString*,NSNumber*>* indices;
  static dispatch_once_t once;
  dispatch_once(&once, ^{ indices=@{
    @"select":@0,@"command":@1,@"attack":@2,@"stop":@3,@"hold":@4,@"patrol":@5,
    @"follow":@6,@"hero":@7,@"base":@8,@"escape":@9,@"menu":@10,@"ctrl":@11,
    @"group1":@12,@"group2":@12,@"group3":@12,@"group4":@12,@"group5":@12,
    @"group6":@12,@"group7":@12,@"group8":@12,@"group9":@12,@"group0":@12,
    @"skillQ":@13,@"skillW":@14,@"skillE":@15,@"skillR":@16,
    @"item7":@17,@"item8":@17,@"item4":@17,@"item5":@17,@"item1":@17,@"item2":@17,
    @"shift":@18,@"joystick":@19,@"control":@20,@"move":@21,@"build":@22,@"worker":@23,
    @"hero2":@7,@"hero3":@7,@"townhall":@8,@"townportal":@8,@"teleport":@16,@"subgroup":@24,
    @"custom1":@25,@"custom2":@25,@"custom3":@25,@"custom4":@25,
    @"custom5":@25,@"custom6":@25,@"custom7":@25,@"custom8":@25,
    @"chat":@26,@"learn":@27,@"health":@28,@"quests":@29,@"allies":@30,
    @"utility.settings":@31,@"utility.collapse":@32,@"utility.expand":@33,
    @"utility.done":@34,@"utility.picker":@35,@"utility.minimap":@19,
    @"utility.group.2":@12,@"utility.group.3":@16,@"utility.group.4":@17}; });
  NSNumber* index=ident?indices[ident]:nil;
  if(!index&&[ident hasPrefix:@"skill"])return 16;
  return index?index.integerValue:-1;
}

static UIImage* RFTouchBadgeArtwork(NSInteger race,NSInteger index,CGSize size,BOOL objectOnly=NO) {
  if(race<0||race>3||index<0||index>=36||!isfinite(size.width)||!isfinite(size.height)||
     size.width<=0||size.height<=0||size.width>256||size.height>256)return nil;
  static NSCache<NSString*,UIImage*>* sheets;
  static NSCache<NSString*,UIImage*>* badges;
  static dispatch_once_t once;
  dispatch_once(&once, ^{
    sheets=[NSCache new];sheets.countLimit=1;sheets.totalCostLimit=8*1024*1024;
    badges=[NSCache new];badges.countLimit=256;badges.totalCostLimit=20*1024*1024;
  });
  CGFloat scale=MIN(3.,MAX(1.,UIScreen.mainScreen.scale));
  NSString* key=[NSString stringWithFormat:@"%ld:%ld:%.2f:%.2f:%.0f:%d",(long)race,(long)index,size.width,size.height,scale,objectOnly];
  UIImage* cached=[badges objectForKey:key];if(cached)return cached;
  NSString* name=@[@"TouchBadgesHuman-v2",@"TouchBadgesOrc-v2",@"TouchBadgesNightElf-v2",@"TouchBadgesUndead-v2"][race];
  UIImage* sheet=[sheets objectForKey:name];
  if(!sheet){
    NSString* path=[NSBundle.mainBundle pathForResource:name ofType:@"png" inDirectory:@"TouchArt"];
    sheet=path?[UIImage imageWithContentsOfFile:path]:nil;if(!sheet.CGImage)return nil;
    [sheets setObject:sheet forKey:name cost:CGImageGetBytesPerRow(sheet.CGImage)*CGImageGetHeight(sheet.CGImage)];
  }
  CGFloat width=CGImageGetWidth(sheet.CGImage),height=CGImageGetHeight(sheet.CGImage);
  int col=int(index%6),row=int(index/6);
  CGFloat x=round(col*width/6),y=round(row*height/6);
  CGRect rect=CGRectMake(x,y,round((col+1)*width/6)-x,round((row+1)*height/6)-y);
  if(objectOnly)rect.size.height=round(rect.size.height*.78);
  CGImageRef crop=CGImageCreateWithImageInRect(sheet.CGImage,rect);if(!crop)return nil;
  UIImage* input=[UIImage imageWithCGImage:crop];CGImageRelease(crop);
  UIGraphicsImageRendererFormat* format=[UIGraphicsImageRendererFormat preferredFormat];format.scale=scale;
  if(objectOnly)size.height=size.width*input.size.height/input.size.width;
  UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc]initWithSize:size format:format];
  // Rasterize to an independent, small bitmap. Cached crops never retain sheets.
  UIImage* output=[renderer imageWithActions:^(UIGraphicsImageRendererContext*){
    CGFloat fit=MIN(size.width/input.size.width,size.height/input.size.height);
    CGSize fitted=CGSizeMake(input.size.width*fit,input.size.height*fit);
    [input drawInRect:CGRectMake((size.width-fitted.width)/2,(size.height-fitted.height)/2,fitted.width,fitted.height)];
  }];
  [badges setObject:output forKey:key cost:CGImageGetBytesPerRow(output.CGImage)*CGImageGetHeight(output.CGImage)];return output;
}

// Circular code-native frames keep the paintings' meaning without retaining
// their square borders. Captions occupy their own lower segment, not the art.
static UIImage* RFCircularArtwork(UIImage* art,CGSize size,UIColor* accent,UIColor* surface,BOOL caption) {
 if(!isfinite(size.width)||!isfinite(size.height)||size.width<=0||size.height<=0||size.width>256||size.height>256)return nil;
 static NSCache<NSString*,NSArray*>* cache;static dispatch_once_t once;
 dispatch_once(&once,^{cache=[NSCache new];cache.countLimit=256;cache.totalCostLimit=20*1024*1024;});
 NSString* key=[NSString stringWithFormat:@"%p:%.2f:%.2f:%@:%@:%d",art,size.width,size.height,accent,surface,caption];
 NSArray* previous=[cache objectForKey:key];if(previous)return previous[1];
 UIImage* image=[[[UIGraphicsImageRenderer alloc]initWithSize:size] imageWithActions:^(UIGraphicsImageRendererContext* output){
  CGContextRef c=output.CGContext;CGFloat d=MIN(size.width,size.height);
  CGRect circle=CGRectMake((size.width-d)/2+1,(size.height-d)/2+1,d-2,d-2);
  UIBezierPath* rim=[UIBezierPath bezierPathWithOvalInRect:circle];[rim addClip];
  CGColorSpaceRef cs=CGColorSpaceCreateDeviceRGB();
  NSArray* colors=@[(id)accent.CGColor,(id)[UIColor colorWithWhite:.14 alpha:1].CGColor,(id)[accent colorWithAlphaComponent:.85].CGColor];
  CGFloat stops[]={0,.58,1};CGGradientRef gradient=CGGradientCreateWithColors(cs,(__bridge CFArrayRef)colors,stops);
  CGContextDrawLinearGradient(c,gradient,CGPointMake(0,0),CGPointMake(d,d),0);CGGradientRelease(gradient);CGColorSpaceRelease(cs);
  CGRect well=CGRectInset(circle,2,2);UIBezierPath* inner=[UIBezierPath bezierPathWithOvalInRect:well];[surface setFill];[inner fill];
  CGContextSaveGState(c);[inner addClip];
  if(art){
   // Captioned actions preserve wide silhouettes. Original spell tiles fill
   // the clipped well, removing inset square edges around the spell painting.
   CGRect content=caption?CGRectMake(circle.origin.x+d*.16,circle.origin.y+d*.09,d*.68,d*.62):well;
   CGFloat ratio=caption?MIN(content.size.width/art.size.width,content.size.height/art.size.height):MAX(content.size.width/art.size.width,content.size.height/art.size.height);
   CGSize fitted=CGSizeMake(art.size.width*ratio,art.size.height*ratio);
   [art drawInRect:CGRectMake(CGRectGetMidX(content)-fitted.width/2,CGRectGetMidY(content)-fitted.height/2,fitted.width,fitted.height)];
  }
  if(caption){
   CGRect lane=CGRectMake(circle.origin.x,circle.origin.y+d*.75,d,d*.25);
   [[surface colorWithAlphaComponent:.97] setFill];UIRectFill(lane);
   CGContextSetStrokeColorWithColor(c,[accent colorWithAlphaComponent:.45].CGColor);CGContextSetLineWidth(c,.7);
   CGContextMoveToPoint(c,circle.origin.x+d*.17,lane.origin.y);CGContextAddLineToPoint(c,circle.origin.x+d*.83,lane.origin.y);CGContextStrokePath(c);
  }
  CGContextRestoreGState(c);[[UIColor colorWithWhite:1 alpha:.16] setStroke];inner.lineWidth=.7;[inner stroke];
 }];
 // Retain the source for the lifetime of the pointer-keyed cache entry.
 // Short-lived spell captures must never alias a recycled UIImage address.
 [cache setObject:@[art?:NSNull.null,image] forKey:key cost:CGImageGetBytesPerRow(image.CGImage)*CGImageGetHeight(image.CGImage)];return image;
}

// Remove only dark backdrop connected to the cropped tile perimeter.
// Interior shadows remain intact; this runs once per race/action, never per frame.
static UIImage* RFTransparentBadgeObject(UIImage* image) {
 size_t w=CGImageGetWidth(image.CGImage),h=CGImageGetHeight(image.CGImage);
 if(!w||!h||w>1024||h>1024)return image;
 std::vector<uint8_t> pixels(w*h*4),seen(w*h);std::vector<size_t> queue;
 CGColorSpaceRef cs=CGColorSpaceCreateDeviceRGB();
 CGContextRef c=CGBitmapContextCreate(pixels.data(),w,h,8,w*4,cs,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
 CGColorSpaceRelease(cs);if(!c)return image;
 CGContextDrawImage(c,CGRectMake(0,0,w,h),image.CGImage);
 auto visit=[&](size_t n){if(seen[n])return;seen[n]=1;
   auto* p=&pixels[n*4];if(MAX(p[0],MAX(p[1],p[2]))<72){queue.push_back(n);}};
 for(size_t x=0;x<w;++x){visit(x);visit((h-1)*w+x);}
 for(size_t y=0;y<h;++y){visit(y*w);visit(y*w+w-1);}
 for(size_t i=0;i<queue.size();++i){size_t n=queue[i],x=n%w,y=n/w;
   if(x)visit(n-1);if(x+1<w)visit(n+1);if(y)visit(n-w);if(y+1<h)visit(n+w);
 }
 for(size_t n:queue)memset(&pixels[n*4],0,4);
 CGImageRef result=CGBitmapContextCreateImage(c);CGContextRelease(c);
 UIImage* output=result?[UIImage imageWithCGImage:result scale:image.scale orientation:UIImageOrientationUp]:image;
 if(result)CGImageRelease(result);return output;
}

static UIImage* RFRoundBadgeArtwork(NSInteger race,NSInteger index,CGSize size,UIColor* accent,UIColor* surface) {
 UIImage* source=RFTouchBadgeArtwork(race,index,CGSizeMake(96,96),YES);if(!source)return nil;
 // Crop off the original square rim. This operation is cached with the frame.
 static NSCache<NSNumber*,UIImage*>* objects;static dispatch_once_t once;
 dispatch_once(&once,^{objects=[NSCache new];objects.countLimit=144;});
 NSNumber* key=@(race*36+index);UIImage* object=[objects objectForKey:key];
 if(!object){CGFloat w=CGImageGetWidth(source.CGImage),h=CGImageGetHeight(source.CGImage);
  CGImageRef crop=CGImageCreateWithImageInRect(source.CGImage,CGRectMake(w*.07,h*.09,w*.86,h*.85));
  if(!crop)return nil;object=RFTransparentBadgeObject([UIImage imageWithCGImage:crop]);CGImageRelease(crop);[objects setObject:object forKey:key];}
 return RFCircularArtwork(object,size,accent,surface,YES);
}

// Native counterpart of the user-selected Madeira Warcraft icon treatment:
// dark inset, radial illumination, beveled rim, separate readable label region.
static UIImage* RFTouchButtonArtwork(CGSize size, UIColor* accent, UIColor* surface) {
  if(!isfinite(size.width)||!isfinite(size.height)||size.width<=0||size.height<=0)return nil;
  static NSCache<NSString*, UIImage*>* cache;
  static dispatch_once_t once;
  dispatch_once(&once, ^{ cache = [NSCache new]; cache.countLimit = 128; });
  NSString* key = [NSString stringWithFormat:@"%.2f:%.2f:%@:%@",size.width,size.height,accent,surface];
  UIImage* previous = [cache objectForKey:key];
  if(previous)return previous;
  UIGraphicsImageRenderer* renderer = [[UIGraphicsImageRenderer alloc] initWithSize:size];
  UIImage* image = [renderer imageWithActions:^(UIGraphicsImageRendererContext* output) {
    CGContextRef c = output.CGContext;
    CGRect bounds = (CGRect){CGPointZero,size};
    CGFloat d = MIN(size.width,size.height), radius = d*.27;
    UIBezierPath* outer = [UIBezierPath bezierPathWithRoundedRect:CGRectInset(bounds,1,1) cornerRadius:radius];
    [[UIColor colorWithWhite:.035 alpha:1] setFill]; [outer fill];
    CGContextSaveGState(c); [outer addClip];
    CGColorSpaceRef space = CGColorSpaceCreateDeviceRGB();
    NSArray* metal = @[(id)accent.CGColor,(id)[UIColor colorWithWhite:.21 alpha:1].CGColor,
                       (id)[accent colorWithAlphaComponent:.50].CGColor];
    CGFloat stops[] = {0,.52,1};
    CGGradientRef rim = CGGradientCreateWithColors(space,(__bridge CFArrayRef)metal,stops);
    CGContextDrawLinearGradient(c,rim,CGPointZero,CGPointMake(size.width,size.height),0);
    CGGradientRelease(rim); CGContextRestoreGState(c);
    CGRect inset = CGRectInset(bounds,3,3);
    UIBezierPath* well = [UIBezierPath bezierPathWithRoundedRect:inset cornerRadius:MAX(2,radius-2)];
    [[UIColor colorWithWhite:.025 alpha:1] setFill]; [well fill];
    CGContextSaveGState(c); [well addClip];
    NSArray* colors = @[(id)[accent colorWithAlphaComponent:.20].CGColor,
                        (id)surface.CGColor,(id)[UIColor colorWithWhite:.025 alpha:1].CGColor];
    CGFloat radialStops[] = {0,.65,1};
    CGGradientRef glow = CGGradientCreateWithColors(space,(__bridge CFArrayRef)colors,radialStops);
    CGPoint center = CGPointMake(size.width*.5,size.height*.38);
    CGContextDrawRadialGradient(c,glow,center,0,center,d*.64,kCGGradientDrawsAfterEndLocation);
    CGGradientRelease(glow); CGContextRestoreGState(c);
    [[UIColor colorWithWhite:0 alpha:.85] setStroke];well.lineWidth=1;[well stroke];
    // Restrained corner facets recall forged race armor without a loud halo.
    CGContextSetStrokeColorWithColor(c,[accent colorWithAlphaComponent:.70].CGColor);
    CGContextSetLineWidth(c,1.25);
    for(int i=0;i<2;++i){CGFloat x=i?size.width-8:8,sign=i?-1:1;
      CGContextMoveToPoint(c,x,size.height*.35);CGContextAddLineToPoint(c,x,size.height*.24);
      CGContextAddLineToPoint(c,x+sign*d*.10,size.height*.15);CGContextStrokePath(c);
    }
    CGColorSpaceRelease(space);
  }];
  [cache setObject:image forKey:key];return image;
}
