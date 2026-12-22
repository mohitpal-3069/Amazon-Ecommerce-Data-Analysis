"""Rebuild the portable Power BI project after running export_bi.py."""
import base64, csv, json, uuid
from pathlib import Path
from datetime import date

root=Path(__file__).resolve().parent
report="Amazon.Report"
model="Amazon.SemanticModel"
folder=report+"/definition/"
base="https://developer.microsoft.com/json-schemas/fabric/"
def save(path,d,schema=None):
    p=root/path
    p.parent.mkdir(exist_ok=True,parents=True)
    if schema:
        d={"$schema":base+schema+"/schema.json",**d}
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf8")

def definition(path,d,s):
    save(folder+path+".json",d,"item/report/definition/"+s)

save("Amazon.pbip",dict(version="1.0",artifacts=[dict(report=dict(path=report))],settings=dict(enableAutoRecovery=True)),"pbip/pbipProperties/1.0.0")
save(report+"/definition.pbir",dict(version="4.0",datasetReference=dict(byPath=dict(path="../"+model))),"item/report/definitionProperties/2.0.0")
save(model+"/definition.pbism",dict(version="1.0",settings={}),"item/semanticModel/definitionProperties/1.0.0")
definition("version",dict(version="2.0.0"),"versionMetadata/1.0.0")
definition("report",dict(themeCollection=dict(baseTheme=dict(name="CY24SU06",reportVersionAtImport="5.55",type="SharedResources"))),"report/2.0.0")

tables=[]
measures={}
for line in (root/"Measures.dax").read_text().splitlines():
    if line.strip():
        name,dax=line.split(" = ",1)
        measures[name]=dax
owners={k:"Products" for k in measures}
types={"string":"type text","int64":"Int64.Type","double":"type number"}
for t in ["Products"]:
    f=root/(t+".csv")
    data=f.read_bytes()
    fields=next(csv.reader(data.decode("utf-8-sig").splitlines()))
    cols=[]
    for c in fields:
        typ="double" if c in ["price","list_price","rating","saving"] else "int64" if c in ["rating_count","discount_pct","mismatch"] else "string"
        col=dict(name=c,dataType=typ,sourceColumn=c,summarizeBy="none")
        if typ=="dateTime":col["formatString"]="dd MMM yyyy"
        cols.append(col)
    spec=", ".join('{"'+c['name']+'", '+types[c['dataType']]+'}' for c in cols)
    chunks=",".join('"'+base64.b64encode(data[i:i+18000]).decode()+'"' for i in range(0,len(data),18000))
    expr=['let','    Raw = Binary.FromText(Text.Combine({'+chunks+'}), BinaryEncoding.Base64),',
          '    CSV = Csv.Document(Raw,[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),',
          '    Headers = Table.PromoteHeaders(CSV,[PromoteAllScalars=true]),',
          '    Typed = Table.TransformColumnTypes(Headers,{'+spec+'},"en-US")','in','    Typed']
    ms=[dict(name=k,expression=v,formatString="0.0%" if k in ["Deep Share","Rating Coverage","Average Discount","Median Discount"] else "0.00" if "Rating" in k else "#,0") for k,v in measures.items()]
    tables.append(dict(name=t,columns=cols,measures=ms,partitions=[dict(name=t,mode="import",source=dict(type="m",expression=expr))]))
rels=[]
save(model+"/model.bim",dict(name="Amazon",compatibilityLevel=1600,model=dict(culture="en-US",defaultPowerBIDataSourceVersion="powerBI_V3",tables=tables,relationships=rels)))

def literal(v):
    return {"expr":{"Literal":{"Value":v}}}
def color(hexcode):
    return {"solid":{"color":literal("'"+hexcode+"'")}}
def field(ref):
    t,c=ref.split(".",1) if "." in ref else (owners[ref],ref)
    kind="Column" if "." in ref else "Measure"
    return {kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=c)}
def visual(kind,title,box,roles,sort=None):
    global z
    z+=1
    name=f"{pageid[:16]}{z:04x}"
    x,y,w,h=box
    state={role:dict(projections=[dict(field=field(r),queryRef=r if "." in r else owners[r]+"."+r) for r in refs]) for role,refs in roles.items()}
    query=dict(queryState=state)
    if sort:
        query["sortDefinition"]=dict(sort=[dict(field=field(sort),direction="Ascending" if "." in sort else "Descending")])
    obj=dict(title=[dict(properties=dict(show=literal("true"),text=literal("'"+title+"'"),fontColor=color("#18243A"),fontSize=literal("12D")))],
             background=[dict(properties=dict(show=literal("true"),color=color("#FFFFFF"),transparency=literal("0D")))],
             border=[dict(properties=dict(show=literal("true"),color=color("#E0E4ED"),radius=literal("10D")))])
    v=dict(visualType=kind,query=query,visualContainerObjects=obj,drillFilterOtherVisuals=True)
    if kind in ["barChart","clusteredColumnChart","lineChart"]:
        v["objects"]=dict(dataPoint=[dict(properties=dict(defaultColor=color("#E07910")))])
    if kind=="slicer":
        v["objects"]=dict(data=[dict(properties=dict(mode=literal("'Dropdown'")))],header=[dict(properties=dict(show=literal("false")))])
    definition("pages/"+pageid+"/visuals/"+name+"/visual",dict(name=name,position=dict(x=x,y=y,width=w,height=h,z=z*1000,tabOrder=z*1000),visual=v),"visualContainer/2.1.0")

pages=[]
for n,(label,metrics,filters,plots) in enumerate([
 ("Overview",["Product Count","Median Price","Median Discount","Average Rating"],["Products.main_category","Products.price_band"],
 [("barChart","Products by category","Products.main_category",["Product Count"]),("clusteredColumnChart","Price bands · INR","Products.price_band",["Product Count"])]),
 ("Price comparison",["Median Price","Median List","Median Saving","Scenario Price"],["Products.main_category","Products.sub_category"],
 [("barChart","Median price by subcategory · INR","Products.sub_category",["Median Price"]),("clusteredColumnChart","Current vs 15% off list","Products.price_band",["Median Price","Scenario Price"])]),
 ("Discounts",["Deep Discounts","Deep Share","Average Discount","Mismatch Count"],["Products.main_category","Products.price_band"],
 [("barChart","Mean discount by category","Products.main_category",["Average Discount"]),("clusteredColumnChart","Products by discount band","Products.discount_band",["Product Count"])]),
 ("Rating evidence",["Rated Products","Rating Coverage","Weighted Rating","Low Evidence"],["Products.main_category","Products.discount_band"],
 [("barChart","Average rating by category","Products.main_category",["Average Rating"]),("clusteredColumnChart","Products by rating count tier","Products.evidence",["Product Count"])])
],1):
    pageid=f"{n:020x}"
    pages.append(pageid)
    z=0
    definition("pages/"+pageid+"/page",dict(name=pageid,displayName=f"0{n}   {label}",displayOption="FitToPage",height=760,width=1320,objects=dict(background=[dict(properties=dict(color=color("#F1F3F8"),transparency=literal("0D")))])),"page/2.0.0")
    for i,r in enumerate(filters):
        visual("slicer",("AMAZON    /    "+label.upper()+"     •     " if i==0 else "")+r.split(".")[1].replace("_"," ").title(),(20+i*650,16,630,86),dict(Values=[r]))
    for i,m in enumerate(metrics):
        visual("card",m,(20+i*325,118,305,134),dict(Values=[m]))
    for i,(kind,title,axis,vals) in enumerate(plots):
        visual(kind,title,(20+i*750,270,730 if not i else 530,470),dict(Category=[axis],Y=vals),vals[0] if kind=="barChart" else axis)
definition("pages/pages",dict(pageOrder=pages,activePageName=pages[0]),"pagesMetadata/1.0.0")
