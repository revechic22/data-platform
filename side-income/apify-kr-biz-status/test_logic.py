from src.logic import normalize, checksum_ok, map_record, invalid_record, chunks
# build a number with a valid check digit from 9 digits
def make(n9):
    d=[int(c) for c in n9]; W=(1,3,7,1,3,7,1,3,5)
    s=sum(a*b for a,b in zip(d,W))+(d[8]*5)//10
    return n9+str((10-s%10)%10)
v=make("220816251"); assert checksum_ok(v), v
assert v=="2208162517", v
assert not checksum_ok(v[:9]+str((int(v[9])+1)%10))
assert normalize("220-81-62517")=="2208162517"
assert not checksum_ok("123"), "short"
row={"b_no":v,"b_stt":"계속사업자","b_stt_cd":"01","tax_type":"부가가치세 일반과세자","tax_type_cd":"01","end_dt":"","utcc_yn":"N","tax_type_change_dt":"","invoice_apply_dt":"","rbf_tax_type":"해당없음","rbf_tax_type_cd":"99"}
m=map_record(row,"220-81-62517"); assert m["status"]=="active" and m["taxType"]=="vat_general" and m["formatted"]=="220-81-62517" and m["closedDate"] is None
row2={"b_no":"1234567891","b_stt":"","b_stt_cd":"","tax_type":"국세청에 등록되지 않은 사업자등록번호입니다.","tax_type_cd":"","end_dt":""}
m2=map_record(row2,"x"); assert m2["registered"] is False and m2["status"]=="not_registered" and m2["taxType"] is None
row3=dict(row,b_stt_cd="03",end_dt="20240131"); assert map_record(row3,v)["closedDate"]=="2024-01-31" and map_record(row3,v)["status"]=="closed"
assert invalid_record("abc","")["status"]=="invalid_number"
assert [len(c) for c in chunks(list(range(250)))]==[100,100,50]
print("all logic tests passed")
