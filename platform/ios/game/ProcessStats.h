#pragma once
#include <mach/mach.h>
#include <mach/mach_time.h>
#include <cstdint>
namespace refrozen::ios {
struct ProcessUsage {bool cpuValid=false,memoryValid=false;double cpuSeconds=0;uint64_t footprint=0;};
inline ProcessUsage ReadProcessUsage(){
  ProcessUsage usage;
  // One atomic task snapshot includes both living and terminated threads;
  // avoid racing two task_info calls as a worker exits between them.
  task_absolutetime_info_data_t cpu{};
  mach_msg_type_number_t count=TASK_ABSOLUTETIME_INFO_COUNT;
  mach_timebase_info_data_t timebase{};
  if(task_info(mach_task_self(),TASK_ABSOLUTETIME_INFO,reinterpret_cast<task_info_t>(&cpu),&count)==KERN_SUCCESS&&
     mach_timebase_info(&timebase)==KERN_SUCCESS&&timebase.denom){
    usage.cpuValid=true;
    usage.cpuSeconds=(double(cpu.total_user)+double(cpu.total_system))*double(timebase.numer)/double(timebase.denom)/1e9;
  }
  task_vm_info_data_t vm{};count=TASK_VM_INFO_COUNT;
  if(task_info(mach_task_self(),TASK_VM_INFO,reinterpret_cast<task_info_t>(&vm),&count)==KERN_SUCCESS){
    usage.memoryValid=true;usage.footprint=vm.phys_footprint;
  }
  return usage;
}
}
