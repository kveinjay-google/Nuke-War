// Read-only fixed-binary target inspection; output is proprietary-derived/local.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.util.*;
public class touch_target_evidence extends GhidraScript {
 public void run() throws Exception {
  if(getScriptArgs().length==0||getScriptArgs().length>32)
   throw new IllegalArgumentException("Supply 1..32 guest addresses; run with -readOnly -noanalysis");
  println("IDENTITY "+currentProgram.getExecutablePath()+" SHA256="+currentProgram.getExecutableSHA256());
  DecompInterface dc=new DecompInterface();
  dc.openProgram(currentProgram);
  Set<Address> seen=new HashSet<>();
  try {
   for(String arg:getScriptArgs()) {
    Address a=toAddr(arg);println("POINT "+a);
    ReferenceIterator refs=currentProgram.getReferenceManager().getReferencesTo(a);
    int refCount=0;
    while(refs.hasNext()&&refCount<128) {
     Reference r=refs.next();Function caller=currentProgram.getFunctionManager().getFunctionContaining(r.getFromAddress());
     println("REF "+r+" function="+(caller==null?"none":caller.getEntryPoint()));
     refCount++;
    }
    if(refs.hasNext())println("REF_TRUNCATED limit=128");
    Instruction instruction=currentProgram.getListing().getInstructionContaining(a);
    if(instruction==null)println("NO_INSTRUCTION_AT "+a);
    else {
     println("INSTRUCTION_CONTAINING_POINT "+instruction.getAddress()+" "+instruction);
     for(int n=0;instruction!=null&&n<24;n++,instruction=instruction.getNext())
      println("INSN "+instruction.getAddress()+" "+instruction);
    }
    Function f=currentProgram.getFunctionManager().getFunctionContaining(a);
    if(f==null){println("NO_ANALYZED_FUNCTION "+a);continue;}
    if(!seen.add(f.getEntryPoint()))continue;
    println("FUNCTION "+f.getEntryPoint()+" "+f.getName());
    DecompileResults result=dc.decompileFunction(f,20,monitor);
    if(result.decompileCompleted()&&result.getDecompiledFunction()!=null)
     println(result.getDecompiledFunction().getC());
    else println("DECOMPILE_FAILED "+result.getErrorMessage());
   }
  } finally {dc.dispose();}
 }
}
