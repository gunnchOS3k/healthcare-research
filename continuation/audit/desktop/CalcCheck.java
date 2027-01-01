import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.sun.star.beans.PropertyValue;
import com.sun.star.bridge.XUnoUrlResolver;
import com.sun.star.comp.helper.Bootstrap;
import com.sun.star.frame.XComponentLoader;
import com.sun.star.frame.XDesktop;
import com.sun.star.sheet.*;
import com.sun.star.table.XCellRange;
import com.sun.star.uno.UnoRuntime;
import com.sun.star.uno.XComponentContext;
import com.sun.star.util.XCloseable;
import com.sun.star.util.XModifiable;
import com.sun.star.container.XNameAccess;

public class CalcCheck {
    static <T> T cast(Class<T> type, Object o) {return Objects.requireNonNull(UnoRuntime.queryInterface(type,o));}
    static PropertyValue option(String name,Object setting){
        PropertyValue p=new PropertyValue();p.Name=name;p.Value=setting;return p;
    }
    static void run(Object desktop,String file,String tests,String output) throws Exception {
        PropertyValue[] flags={option("Hidden",true),option("ReadOnly",false),
                option("MacroExecutionMode",(short)0),option("UpdateDocMode",(short)0)};
        Object doc=cast(XComponentLoader.class,desktop).loadComponentFromURL(
                        Path.of(file).toUri().toString(),"_blank",0,flags);
        if(doc==null)throw new IOException("Could not load disposable workbook");
        try(PrintWriter out=new PrintWriter(Files.newBufferedWriter(Path.of(output)))) {
            XCalculatable calc=cast(XCalculatable.class,doc);
            calc.enableAutomaticCalculation(false);
            XNameAccess sheets=cast(XNameAccess.class,cast(XSpreadsheetDocument.class,doc).getSheets());
            Map<String,XCellRangeData> cache=new HashMap<>();
            for(String line:Files.readAllLines(Path.of(tests))){
                ArrayList<String> result=new ArrayList<>();
                boolean reading=false;
                for(String step:line.split("\\t")){
                    String[] items=step.split("=",2);
                    String[] dest=items[0].split("!");
                    if(!cache.containsKey(items[0])){
                        XCellRange range=cast(XCellRange.class,sheets.getByName(dest[0])).getCellRangeByName(dest[1]);
                        cache.put(items[0],cast(XCellRangeData.class,range));
                    }
                    XCellRangeData cells=cache.get(items[0]);
                    if(items.length==2){
                        if(reading)throw new IOException("Unexpected write");
                        if(items[1].equals("blank")){
                            cast(XSheetOperation.class,cells).clearContents(7);continue;
                        }
                        String[] lines=items[1].split("/");
                        Object[][] data=new Object[lines.length][];
                        for(int j=0;j<lines.length;j++)data[j]=Arrays.stream(lines[j].split(",")).map(Double::valueOf).toArray(Object[]::new);
                        try{cells.setDataArray(data);}catch(RuntimeException e){throw new IOException(items[0],e);}
                    }else{
                        if(!reading){calc.calculateAll();reading=true;}
                        for(Object[] r:cells.getDataArray())for(Object value:r)result.add(String.valueOf(value));
                    }
                }
                out.println(String.join("\t",result));
            }
        }finally{
            cast(XModifiable.class,doc).setModified(false);
            cast(XCloseable.class,doc).close(true);
        }
    }
    public static void main(String[] args) throws Exception {
        XComponentContext ctx=Bootstrap.createInitialComponentContext((Map<String,Object>)null);
        XUnoUrlResolver resolver=cast(XUnoUrlResolver.class,ctx.getServiceManager().createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver",ctx));
        Object current=null;
        for(int n=0;n<100;n++){
            try {current=resolver.resolve("uno:"+args[0]+";urp;StarOffice.ComponentContext");break;}
            catch(com.sun.star.connection.NoConnectException e){if(n==99)throw e;Thread.sleep(150);}
        }
        XComponentContext target=cast(XComponentContext.class,current);
        Object desktop=target.getServiceManager().createInstanceWithContext("com.sun.star.frame.Desktop",target);
        try{for(int i=1;i<args.length;i+=3)run(desktop,args[i],args[i+1],args[i+2]);}
        finally{cast(XDesktop.class,desktop).terminate();}
    }
}
