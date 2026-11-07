#pragma once
#import <UIKit/UIKit.h>
#include "LanSettings.h"
#include <ifaddrs.h>
#include <net/if.h>
inline NSString* RFLanText(NSString* zh,NSString* en){return [NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?zh:en;}
inline NSString* RFLanAddresses(){
  NSMutableArray* values=[NSMutableArray array];ifaddrs* list=nullptr;
  if(getifaddrs(&list)==0){for(auto* p=list;p;p=p->ifa_next){
    if(!p->ifa_addr||p->ifa_addr->sa_family!=AF_INET||!(p->ifa_flags&IFF_UP)||(p->ifa_flags&IFF_LOOPBACK))continue;
    char buffer[INET_ADDRSTRLEN]{};auto* a=reinterpret_cast<sockaddr_in*>(p->ifa_addr);
    if(inet_ntop(AF_INET,&a->sin_addr,buffer,sizeof(buffer)))[values addObject:[NSString stringWithFormat:@"%s · %s",p->ifa_name,buffer]];
  }freeifaddrs(list);}
  return values.count?[values componentsJoinedByString:@"\n"]:RFLanText(@"当前没有可用的 IPv4 网络",@"No active IPv4 network");
}
@interface RFLanSettingsController : UIViewController
@property(nonatomic,strong) NSUserDefaults* defaults;
@property(nonatomic,strong) UITextField* peers;
@property(nonatomic,strong) UILabel* error;
- (void)savePeers;
@end
@implementation RFLanSettingsController
- (instancetype)init {if((self=[super init])){self.defaults=NSUserDefaults.standardUserDefaults;self.modalPresentationStyle=UIModalPresentationFormSheet;self.preferredContentSize=CGSizeMake(660,540);}return self;}
- (UILabel*)label:(NSString*)text heading:(BOOL)heading {
  UILabel* l=[UILabel new];l.text=text;l.numberOfLines=0;l.textColor=heading?[UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1]:[UIColor colorWithRed:.84 green:.89 blue:.94 alpha:1];l.font=[UIFont systemFontOfSize:heading?26:17 weight:heading?UIFontWeightBold:UIFontWeightRegular];return l;
}
- (void)viewDidLoad {
  [super viewDidLoad];self.view.backgroundColor=[UIColor colorWithRed:.035 green:.065 blue:.10 alpha:1];self.view.accessibilityIdentifier=@"launcher.lan.panel";
  UIScrollView* scroll=[UIScrollView new];scroll.translatesAutoresizingMaskIntoConstraints=NO;scroll.keyboardDismissMode=UIScrollViewKeyboardDismissModeInteractive;[self.view addSubview:scroll];
  UIStackView* stack=[UIStackView new];stack.axis=UILayoutConstraintAxisVertical;stack.spacing=18;stack.translatesAutoresizingMaskIntoConstraints=NO;[scroll addSubview:stack];
  [stack addArrangedSubview:[self label:RFLanText(@"局域网连接",@"LAN connection") heading:YES]];
  [stack addArrangedSubview:[self label:RFLanText(@"本机 IPv4 地址",@"Local IPv4 addresses") heading:NO]];
  UILabel* addresses=[self label:RFLanAddresses() heading:NO];addresses.font=[UIFont monospacedSystemFontOfSize:16 weight:UIFontWeightRegular];addresses.accessibilityIdentifier=@"launcher.lan.addresses";[stack addArrangedSubview:addresses];
  [stack addArrangedSubview:[self label:RFLanText(@"填写主机或其他玩家的 IPv4 地址。多个地址用逗号分隔，最多 16 个。此方式发送原版房间发现数据到指定地址；留空使用原版广播。",@"Enter the IPv4 address of the host or other players. Separate up to 16 addresses with commas. Original room-discovery packets are sent to these peers; leave empty for original broadcast.") heading:NO]];
  self.peers=[UITextField new];self.peers.text=RFStoredLanPeers(self.defaults);self.peers.placeholder=@"192.168.1.20,192.168.1.21";self.peers.accessibilityIdentifier=@"launcher.lan.peers";self.peers.borderStyle=UITextBorderStyleRoundedRect;self.peers.keyboardType=UIKeyboardTypeNumbersAndPunctuation;self.peers.autocorrectionType=UITextAutocorrectionTypeNo;self.peers.autocapitalizationType=UITextAutocapitalizationTypeNone;self.peers.clearButtonMode=UITextFieldViewModeWhileEditing;[self.peers.heightAnchor constraintGreaterThanOrEqualToConstant:48].active=YES;[stack addArrangedSubview:self.peers];
  self.error=[self label:@"" heading:NO];self.error.textColor=[UIColor colorWithRed:1 green:.65 blue:.50 alpha:1];self.error.accessibilityIdentifier=@"launcher.lan.error";[stack addArrangedSubview:self.error];
  [stack addArrangedSubview:[self label:RFLanText(@"双方需同一局域网、匹配 1.26a 版本，并允许本地网络和防火墙访问。保存后在下次开始游戏时生效，再进入原版“局域网”。当前签名未启用自动广播发现；手动连接仍需实测。",@"Both players need the same LAN, matching 1.26a versions, and Local Network/firewall access. Save, then start the game and open its Local Area Network screen. This signing profile does not enable automatic broadcast discovery; manual connection still requires testing.") heading:NO]];
  UIStackView* actions=[UIStackView new];actions.axis=UILayoutConstraintAxisHorizontal;actions.spacing=16;actions.distribution=UIStackViewDistributionFillEqually;
  for(int i=0;i<2;i++){UIButton* button=[UIButton buttonWithType:UIButtonTypeSystem];UIButtonConfiguration* c=UIButtonConfiguration.filledButtonConfiguration;c.title=i?RFLanText(@"保存",@"Save"):RFLanText(@"取消",@"Cancel");c.baseBackgroundColor=[UIColor colorWithRed:i?.40:.13 green:i?.30:.22 blue:i?.14:.32 alpha:1];c.baseForegroundColor=[UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1];c.contentInsets=NSDirectionalEdgeInsetsMake(14,18,14,18);button.configuration=c;button.accessibilityIdentifier=i?@"launcher.lan.save":@"launcher.lan.cancel";[button addTarget:self action:i?@selector(savePeers):@selector(cancelPeers) forControlEvents:UIControlEventTouchUpInside];[button.heightAnchor constraintGreaterThanOrEqualToConstant:48].active=YES;[actions addArrangedSubview:button];}[stack addArrangedSubview:actions];
  [NSLayoutConstraint activateConstraints:@[[scroll.leadingAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.leadingAnchor],[scroll.trailingAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.trailingAnchor],[scroll.topAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.topAnchor],[scroll.bottomAnchor constraintEqualToAnchor:self.view.keyboardLayoutGuide.topAnchor],[stack.leadingAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.leadingAnchor constant:24],[stack.trailingAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.trailingAnchor constant:-24],[stack.topAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.topAnchor constant:24],[stack.bottomAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.bottomAnchor constant:-24],[stack.widthAnchor constraintEqualToAnchor:scroll.frameLayoutGuide.widthAnchor constant:-48]]];
}
- (void)savePeers {
  if(!RFSaveLanPeers(self.defaults,self.peers.text)){self.error.text=RFLanText(@"地址无效。请填写最多 16 个 IPv4 地址，不要填写端口、网址或广播地址。原设置已保留。",@"Invalid address. Enter up to 16 IPv4 addresses without ports, URLs or broadcast addresses. Previous settings are retained.");return;}
  [self.view endEditing:YES];[self dismissViewControllerAnimated:YES completion:nil];
}
- (void)cancelPeers {[self.view endEditing:YES];[self dismissViewControllerAnimated:YES completion:nil];}
@end
