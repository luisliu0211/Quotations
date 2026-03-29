import re

with open('fabric_quote_edit.html', 'r', encoding='utf-8') as f:
    edit_content = f.read()

# 1. 抓出 Modal 區塊 (包含 clientModal, machineModal, yarnModal, loadingOverlay)
modal_pattern = re.compile(r'(<div id="clientModal" class="modal">.*?</div>\s*<div id="loadingOverlay">.*?</div>)', re.DOTALL)
modal_match = modal_pattern.search(edit_content)
modal_html = modal_match.group(1) if modal_match else ""

# 修正 modal class 名稱，避免與拷貝彈窗衝突
modal_html = modal_html.replace('class="modal-content"', 'class="db-modal-content"')
# 不需要 "☁️ 同步 Google Drive Json檔案" 這些東西，它們應該不在 modal_html 內（在 490 行附近）

# 2. 抓出資料庫定義區 (yarnDB, clientDB, machineDB 到 resetDBForm)
db_logic_pattern = re.compile(r'(/\* --- 1\. 資料庫初始化 ---\s*\*/.*?)(\/\* --- 5\. 報價單動態行編輯與計算 ---\s*\*/)', re.DOTALL)
db_logic_match = db_logic_pattern.search(edit_content)
db_js = db_logic_match.group(1) if db_logic_match else ""

# 3. 抓出存檔與匯出邏輯
# saveCloudDB, exportToPDF, exportExcel, exportClientDB, exportMachineDB, syncCloudAll, exportToExcel
extra_js_pattern = re.compile(r'(async function saveCloudDB.*?)(?=/\*|$)', re.DOTALL)
extra_js_match = extra_js_pattern.search(edit_content)
extra_js = extra_js_match.group(1) if extra_js_match else ""
# 只要需要的函式，我們不需要 exportToPDF 等等，不過也沒關係，可以直接插入，但我可以更精確一點
# 為了避免多拷貝不需要的，寫個 regex 單獨抓
save_cloud_pattern = re.search(r'(async function saveCloudDB\(dbType, data\).*?}\n)', edit_content, re.DOTALL)
sync_cloud_pattern = re.search(r'(async function syncCloudAll\(btn\).*?^        }\n)', edit_content, re.DOTALL | re.MULTILINE)
export_excel_pattern = re.search(r'(function exportExcel\(data, sheetName, fileName\).*?}\n.*?function exportMachineDB\(\).*?}\n)', edit_content, re.DOTALL)
export_yarn_pattern = re.search(r'(function exportToExcel\(\)\s*{.*?^        }\n)', edit_content, re.DOTALL | re.MULTILINE)

save_js = save_cloud_pattern.group(1) if save_cloud_pattern else ""
sync_js = sync_cloud_pattern.group(1) if sync_cloud_pattern else ""
export_js = export_excel_pattern.group(1) if export_excel_pattern else ""
eryarn_js = export_yarn_pattern.group(1) if export_yarn_pattern else ""

# 組合 JS
full_js = "\n" + db_js + "\n" + save_js + "\n" + sync_js + "\n" + export_js + "\n" + eryarn_js + "\n"

# 4. 把 HTML 跟 JS 插入到 list.html
with open('fabric_quote_list.html', 'r', encoding='utf-8') as f:
    list_content = f.read()

# 插入 Modal HTML 到 </script> 之前
list_content = list_content.replace('<script>', modal_html + '\n    <script>')
# 插入 JS 到 </script> 結尾之前
list_content = list_content.replace('</script>\n</body>', full_js + '\n    </script>\n</body>')

with open('fabric_quote_list.html', 'w', encoding='utf-8') as f:
    f.write(list_content)

print(f"Modal extracted: {len(modal_html)} bytes")
print(f"DB JS extracted: {len(db_js)} bytes")
print(f"Save JS extracted: {len(save_js)} bytes")
print(f"Sync JS extracted: {len(sync_js)} bytes")
