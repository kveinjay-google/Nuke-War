import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
public class analyzer_point_evidence extends GhidraScript {
 public void run() throws Exception {
  for (String s:getScriptArgs()) {
   Address a=toAddr(s); println("POINT "+a);
   Instruction in=currentProgram.getListing().getInstructionContaining(a);
   println("CONTAINING "+in+" @ "+(in==null?"none":in.getAddress()));
   Function f=currentProgram.getFunctionManager().getFunctionContaining(a); println("FUNCTION "+f);
   byte[] raw=new byte[32]; currentProgram.getMemory().getBytes(a.subtract(16),raw); String hex=""; for(byte b:raw) hex+=String.format("%02x ",b&255); println("BYTES @"+a.subtract(16)+" "+hex);
   Data data=currentProgram.getListing().getDataContaining(a); if(data!=null) println("DATA "+data.getAddress()+" "+data.getDataType()+" value="+data.getDefaultValueRepresentation());
   for(Address p=a.subtract(8);p.compareTo(a.add(8))<=0;p=p.add(1)) {
    ReferenceIterator it=currentProgram.getReferenceManager().getReferencesTo(p);
    while(it.hasNext()){Reference r=it.next(); println("REF "+r.getFromAddress()+" -> "+p+" "+r.getReferenceType()+" "+currentProgram.getListing().getCodeUnitContaining(r.getFromAddress()));}
   }
  }
 }
}
