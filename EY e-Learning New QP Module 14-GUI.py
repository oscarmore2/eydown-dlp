import time
import subprocess
import logging
import sys
from tkinter import Tk, Button, Text, Scrollbar, END
import threading


import sys
import os


def app_path():
    """Returns the base application path."""
    if hasattr(sys, 'frozen'):
        # Handles PyInstaller
        return os.path.dirname(sys.executable)  # 使用pyinstaller打包后的exe目录
    return os.path.dirname(__file__)  # 没打包前的py目录

# print(f"使用pyinstaller打包后的exe目录 {app_path()}")

# def app_path():
#     if getattr(sys, 'frozen', False):  # 检查是否为打包环境
#         app_path = sys.executable  # 获取可执行文件路径
#         # 从 Contents/MacOS/YourApp 回溯到 .app 同级目录
#         parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(app_path))))
#         # print(parent_dir)
#     else:
#         parent_dir = os.path.dirname(os.path.abspath(__file__))  # 开发环境
#     return parent_dir

# print(sys.executable)
# print(app_path())


# 动态获取资源目录路径
def get_resource_dir():
    if getattr(sys, 'frozen', False):  # py2app 打包环境
        resource_dir = os.path.join(os.path.dirname(
            sys.executable), '..', 'Resources')
        resource_dir = os.path.normpath(resource_dir)
    else:  # 开发环境
        resource_dir = os.path.dirname(os.path.abspath(__file__))
    return resource_dir


yt_dlp_path = os.path.join(app_path(), 'yt-dlp_macos_legacy')
# print(yt_dlp_path)

# 设置日志，记录下载过程
logging.basicConfig(filename=f'{app_path()}/download.log',
                    level=logging.INFO, format='%(asctime)s - %(message)s')

# 下载命令列表
commands = [
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/2f97343a-a431-451d-95d4-b29f00a925b7/19ff46f8-b6f5-4be4-acca-b29f00a925bc-d6e6117a-51aa-46b2-ad02-b29f00b287b3.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-1-Greeting-from-Lecturer.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/4987deec-bc09-4a27-9768-b2a0003a8478/14bef798-7e81-491c-98aa-b2a0003a847d-3b0a8d8b-9692-4638-bac0-b2a00047c5f2.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-2-Sal-Tax-Unit-1-s8-1-part-1.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/fe7c34c9-1084-447b-aa89-b2a00072348b/b5dbedaa-7f41-4fec-a2da-b2a000723495-57834b6a-2ce8-4cd6-bd98-b2a0007d5790.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-3-Sal-Tax-Unit-1-s8-1-part-2.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/f02c00f9-50e5-4c75-86d4-b2a000723425/695f7b99-4bdf-48cd-8764-b2a00072342d-cf55af7f-6916-4486-8c6e-b2a0007c7197.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-4-Sal-Tax-Unit-1-1506-Q7.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/dfe6fe41-5ab9-456f-999e-b2a000723458/ae1431ad-5618-4310-87b5-b2a000723460-9e9e6cc7-35bb-4dd5-9f32-b2a00076e374.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-5-Sal-Tax-Unit-2-s8-2.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/5fa053a5-3b17-4771-bfec-b2a000729d17/2a523be7-4906-4183-9387-b2a000729d21-de1d2ff2-3985-4089-a9fd-b2a0007dee2f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-6-Sal-Tax-Unit-3-DTA.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/f7c2117d-88b8-45c2-b8ae-b2a000725cc2/a981a54f-efc1-4d19-af66-b2a000725ccb-c42c36bd-076c-4897-96a0-b2a00076a885.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-7-Sal-Tax-Unit-4-s11D.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/77b5e3ee-4a01-4c7d-9de9-b2a00072dda0/19ab781b-9a84-46cf-a77d-b2a00072dda8-7f9f135e-a512-43da-8000-b2a00086c0ff.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-8-Sal-Tax-Unit-5-s9-1-a.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/81295295-e43f-4074-b6c2-b2a00072c638/7e1f47c5-a975-4afd-a43f-b2a00072c63e-d7e0aab5-bf5e-4ad9-a706-b2a0007990f8.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-9-Sal-Tax-Unit-5-retirement-benefits.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/3b530378-31c7-4fee-b807-b29f00a925f4/a8e18a85-b8a1-4e39-82af-b29f00a925ff-634fa244-97be-447e-bbe0-b29f00b60709.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-10-Sal-Tax-Unit-5-accommodation.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/94c4b7ae-e937-4047-9f65-b29f00a9255e/29132eb5-b659-4c44-8209-b29f00a92567-516df064-159e-4642-8286-b29f00b7db16.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-11-Sal-Tax-Unit-5-share-base-payment.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/ad9d3036-5e55-4b0c-b8f8-b29f00a92591/ae659fa1-be0b-410a-8af7-b29f00a9259b-61820024-57a3-4403-96b0-b29f00b13a52.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-12-Sal-Tax-Unit-6-s9-summary.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b88f4009-617f-439b-98d1-b29f00aa0d58/5ca0ed15-1131-4b47-ad2a-b29f00aa0d61-07591f91-fedd-4a9d-976e-b29f00af30e2.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-13-Sal-Tax-Unit-7-s12-1-a-b.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/65d6358c-03f7-49fe-bee6-b29f00a9a88c/50880443-e890-4d56-b6f7-b29f00a9a891-8b87e965-2a33-4a38-815e-b29f00af7836.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-14-Sal-Tax-Unit-7-s12-1-e-misc.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/71b5a935-084c-4837-8b26-b29f00a95fed/1116c5aa-4e86-487c-828b-b29f00a95ff6-c1b6a45d-57b2-4cc7-a4c2-b29f00b09116.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-15-Sal-Tax-Unit-8-s26-ACD-ERC.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d62994eb-77f2-460d-bb05-b29f00a9486b/ffc4dfa0-b5fc-443d-a944-b29f00a94874-fdf66bd4-418e-4df9-9f91-b29f00c38570.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-16-Sal-Tax-Unit-8-s26-HLI.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/31b7ecfc-9700-4ca5-aac7-b2a0003112d6/b0f7d45e-70fa-420b-ad82-b2a0003112df-9e11a3fb-d45c-41e5-ab34-b2a00038b13a.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-17-Sal-Tax-Unit-8-s26-MPF-TVC-QAP-VHIS.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/93f250ff-85cb-4f76-920f-b2a000370be2/2bead49f-f92c-47bc-95b4-b2a000370be7-8159d8c0-ddbf-4d53-8a45-b2a00043d854.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-18-Sal-Tax-Unit-8-s26-DR.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/ba8223ef-1527-4f5e-a796-b2a000370bb7/b122ca0c-8fc8-4919-aa51-b2a000370bbc-07df7172-13da-459e-943e-b2a000528830.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-19-Sal-Tax-Unit-9-Personal-allowances.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/0f33570c-b458-48f2-9788-b2a0003c0f2e/8efd4edd-ba70-45c3-8ca5-b2a0003c0f35-ab0ce90a-a9c1-437b-a1fd-b2a0003fda18.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-20-Sal-Tax-Unit-10-Misc-rate-table.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/2c6a00cf-fe1e-4633-9d40-b2a0003a7b13/4c4fe630-a984-4951-8e63-b2a0003a7b1d-3de16ea6-ee00-4713-8518-b2a0003e966b.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-21-China-Tax-IIT.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/22343021-dcf4-4df1-9596-b2a000402c30/a2dda8f1-7f38-40b8-ba65-b2a000402c37-528859ee-8b2d-4052-be6e-b2a000432cb1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-22-Tax-Planning-1-Unit-1-s61-s61A.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/270b1d4d-b14c-4f34-aa57-b2a000402bf5/82ab9d01-ff01-478e-a642-b2a000402bfe-eda8cc48-ce9a-4370-9b64-b2a00043a11b.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-23-Tax-Planning-1-Unit-2-s9A.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/46857c61-6ed2-454e-9d78-b2a000402c5e/c89f2302-c24a-4e62-9f7a-b2a000402c63-9b159823-56ed-451e-ad1f-b2a000435e30.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-24-Tax-Planning-1-Unit-3-Strategies.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/46857c61-6ed2-454e-9d78-b2a000402c5e/c89f2302-c24a-4e62-9f7a-b2a000402c63-9b159823-56ed-451e-ad1f-b2a000435e30.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-25PP-Sal-Tax-Pilot-Q6.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/eee1738e-3f58-49dc-8d34-b2a00047c171/57ede491-b259-444a-926f-b2a00047c17b-9d2573c5-5681-4b39-b5c9-b2a000494923.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-26PP-Sal-Tax-New-2106-Q7.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/021632fd-3590-4568-9563-b2a00072279a/fc9bddb1-19db-4dbf-bcd8-b2a0007227a2-90e89925-92ea-4211-b4c5-b2a000743f17.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-27PP-Sal-Tax-New-2206-Q7.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/8bf74a4c-0bca-44d9-8f7a-b2a30034a869/3443d368-db4b-4d62-86b6-b2a30034a86e-42c95b8c-9415-4cb1-b09f-b2a3004754d7.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-28PP-Sal-Tax-Enhanced-1906-Case-Q2-Q3.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/bcc5bae8-8078-4c9b-9188-b2a3003cab92/5592ede9-6078-41d9-a59b-b2a3003cab98-40f3c4da-27d9-45ff-8c2c-b2a300475d24.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-29PP-Sal-Tax-Enhanced-1912-Case-Q4.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/ebbce6d3-6ab1-4608-a0a9-b2a30034a841/24e2abec-9c3a-4f9d-9751-b2a30034a84b-23a59f57-03f5-418d-b76d-b2a3003d747a.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-30PP-Sal-Tax-Enhanced-2012-Case-Q3-Q4.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/843a75f7-94ab-4e6d-b4b5-b2a30036a5da/03f51c1f-018c-4fc4-bb86-b2a30036a5e3-63961521-f24e-41f1-886f-b2a300412ab3.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-31PP-Sal-Tax-Enhanced-1506-Q10.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a0834539-6088-4898-abb8-b2a3003cb23d/f3000566-a614-45b8-888d-b2a3003cb247-35924f3d-89a8-40de-9023-b2a300625ee3.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-32-Tax-Admin-Unit-1-to-Unit-2-Procedures.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/c9ef0d3d-ac06-4716-9381-b2a30041ece1/e1de11ae-f962-4a17-ae7e-b2a30041ecef-0f209661-4605-4482-b68c-b2a30052d9ab.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-33-Tax-Admin-Unit-3-to-Unit-4-Obligation-Penalty.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/9935f993-c78a-4d26-b92e-b2a30041ecad/529b82a9-f537-4177-b651-b2a30041ecb4-63db5830-afdd-4b45-a1c6-b2a3004d4af1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-34-Tax-Admin-Unit-5-to-Unit-6-Misc-Field-audit.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/6e513e22-6396-459d-9fe2-b2ad0089acd1/8fde8b27-b129-4dd2-ab15-b2ad0089acdc-a0c57398-44bc-47ea-af0b-b2ad00925cac.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-35PP-Tax-Admin-Pilot-Q9.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/86eb84c3-6636-4378-bae0-b2ad0089a657/e923f86c-9df6-4f23-ac54-b2ad0089a65c-a06c6916-713e-4ef0-9385-b2ad009222e1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-36PP-Tax-Admin-Enhanced-1412-Q4.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/4ef0dbfc-7638-4097-bbfb-b2ad00896e46/a53350a4-18b9-4ecc-ac6c-b2ad00896e4e-53201cfe-c40e-48cf-b164-b2ad0096f788.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-37-Profits-Tax-1-Unit-1-to-4-s14-PE.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e51d76f1-cffc-48f2-9ded-b2ad00896e9e/9eba611e-50b9-4dc7-a26f-b2ad00896ea6-785a5409-a58c-4ee9-a81e-b2ad008e850d.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-38-Profits-Tax-1-Unit-5-capital-receipts.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/14237b84-f3b4-415c-98e6-b2ad00896e76/f0674dfd-37cd-4660-ae13-b2ad00896e7e-564d587f-076f-471f-8db1-b2ad0094d43f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-39-Profits-Tax-1-Unit-5-Tax-certainty-Enhancement.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/ff82a9ae-e809-45e1-b65a-b2ad00896e0f/eb803451-a1c1-4e40-9f7c-b2ad00896e19-c756858f-692d-4a24-a71e-b2ad008ab094.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-40-Profits-Tax-1-Unit-6-DIPN-21-General.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/62282e81-fc37-4f8b-b39e-b2ad008ade92/81259548-ca5f-42b2-a396-b2ad008ade9a-df384e7c-aab9-4e28-909d-b2ad008d50d5.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-41-Profits-Tax-1-Unit-6-DIPN-21-Trading.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7ae7e734-ff12-4ae2-9d59-b2ad008acce4/7601299f-ff5b-4f14-85fb-b2ad008accec-b7bf240a-ca74-4a48-9eb5-b2ad008d9e1e.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-42-Profits-Tax-1-Unit-6-DIPN-21-Manufacturing.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7e87b3d0-daa0-496e-90ab-b2ad008ac615/6ecf1270-afb4-4f9e-893f-b2ad008ac61a-3a7d3d44-3a23-49b9-8f20-b2ad008deee8.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-43-Profits-Tax-1-Unit-6-DIPN-21-Service-Fee.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/53099e8a-ac8f-4cda-a08f-b2ad008ab422/e166fe48-3db1-40c7-a0f9-b2ad008ab427-4a77b978-0de2-4239-89d2-b2ad008f4ce1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-44-Profits-Tax-1-Unit-6-DIPN-21-Interest-Income.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e69196b2-996e-4171-a38a-b2ad008a98cc/c1df7a9a-8aae-4c68-8b28-b2ad008a98d6-49c793b4-bdeb-41b3-b811-b2ad008dd60e.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-45-Profits-Tax-1-Unit-6-DIPN-21-Royalty.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/69ce0e14-ff4e-475c-8ceb-b2ad008a3ff6/7896e4e9-5b72-4e69-ab8e-b2ad008a4000-0ae1903d-769f-4a88-af72-b2ad008c05c1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-46-Profits-Tax-1-Unit-6-DIPN-21-Misc.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/fd1345d5-6cfe-459b-a404-b2ad0089eb8a/ec043a87-ce33-4cc7-be45-b2ad0089eb95-062906dd-9a5c-4f24-b08d-b2ad008e02b1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-47-Profits-Tax-1-Unit-6-Misc-DIPN-39.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e3afd035-2860-4eb5-986d-b2ad008a12f6/f5222b7d-e041-409c-91b1-b2ad008a12fa-85005328-71a7-43e5-8e66-b2ad008d2933.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-48-Profits-Tax-1-Unit-7-Ascertainment-of-income.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/35afb74d-0232-42ff-b16a-b2ad0089cf86/30b5305c-2539-4213-b613-b2ad0089cf8e-76e7728b-6116-4c49-87fc-b2ad009c94dc.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-49-FSIE-Regime-2024-update.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/4d878370-a064-429a-a03c-b2ae0047350f/1c98a12f-2854-4980-9207-b2ae00473517-cb4942b9-4731-49e1-a106-b2ae004d15e9.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-50-Profits-Tax-1-Unit-8-s15-HK-Biz.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/c65b77ea-83d6-4aef-8101-b2ae0047359d/b4d676b7-2ee6-42db-af8c-b2ae004735a1-dc3b43ae-690c-4b47-abf9-b2ae0049df7b.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-51-Profits-Tax-1-Unit-9-Profits-tax-rate.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d438ce33-c0e2-4fc5-a89f-b2ae0047356e/a296235c-0a60-4986-b720-b2ae00473578-1d4e74c6-bbf1-4984-bed9-b2ae004fc3e3.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-52-Profits-Tax-1-Unit-10-s15-Non-residents.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/40d04985-fa39-4540-b84b-b2ae0047353a/ceca3e68-8aa9-47ce-ab3a-b2ae00473543-8fadd142-dd73-4346-97d6-b2ae004a87db.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-53-Profits-Tax-1-Unit-11-s15-Illustration.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b6524272-30bd-47d4-af5c-b2b8006f1bbb/9c1ec58c-aa3d-4192-8f1a-b2b8006f1bc0-87f7a844-8f86-4a83-bf1c-b2b80074e13e.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-54-Profits-Tax-2-Unit-1-to-Unit-3-s16-s17.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/274d29b4-a425-40d6-a8d8-b2b800706813/7ce423db-f1d1-4447-86da-b2b80070681c-f9814808-a897-47c7-be8f-b2b80077aacb.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-55-Profits-Tax-2-Unit-4-s16-1-a-s16-2.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d86b3fa3-70e5-4d7f-9110-b2b800710e7f/1bad97de-e90d-452f-badf-b2b800710e88-865bc6e6-a349-46e4-8d2b-b2b8007859b2.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-56-Profits-Tax-2-Unit-4-s16-2A-to-s16-2CC.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/817d39b3-3b62-405f-9db5-b2b8006fa90b/16e247a3-b497-443e-98a9-b2b8006fa914-c4b27818-8ab0-4507-9fad-b2b80082a3b6.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-57-Profits-Tax-2-Unit-4-s16-1-b-to-f.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/595aa99b-642c-42bf-a13a-b2b800704295/5c58adfe-f36b-40f9-9c53-b2b80070429e-bf3493c1-3c00-40f9-a2d2-b2b8007338f5.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-58-Profits-Tax-2-Unit-5-s16A-to-s16AA.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a66aa47a-96db-448c-b92e-b2b8007009a8/3325f233-5993-4620-b3f7-b2b8007009b1-8563b23a-256a-442c-9c1e-b2b8007557d9.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-59-Profits-Tax-2-Unit-5-s16B.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e6f95388-32c7-49f6-a374-b2b8006f1b61/22f56dec-c16e-4263-8f30-b2b8006f1b6b-6b58c139-2fe8-4a91-b6fe-b2b80075196b.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-60-Profits-Tax-2-Unit-5-s16C-to-s16EC.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/433f9bb9-e55b-492b-b3e8-b2b8006f5baf/a1996232-d339-49a5-bb6f-b2b8006f5bb8-60491532-bef3-42c0-808f-b2b80073120a.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-61-Profits-Tax-2-Unit-5-s16F-to-s16L.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/c25637d4-ecb8-4411-8b7f-b2b8006f1be9/394c2b60-f350-4566-8579-b2b8006f1bef-d524fa3e-b871-43df-8521-b2b80074a1d6.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-62-Profits-Tax-2-Unit-5-s16N.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/3c6882b0-e6c6-482a-b7b1-b2b8006f1b94/eeda0794-ce1b-4954-a2a9-b2b8006f1b99-85e9b2ca-c3dc-4806-8545-b2b800792b17.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-63-Profits-Tax-3-Unit-1-to-Unit-2-7-PM-Part-1.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/ff138f53-23af-4b01-93a8-b2b900415709/d1e034dd-d83b-4c69-9a6b-b2b900415711-2744ca18-c61b-4cfd-914e-b2b90046e2cd.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-64-Profits-Tax-3-Unit-2-8-to-Unit-2-16-PM-Part-2.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/5a453f9a-97c1-4b17-98cb-b2b9004118f9/b1dfc4b4-4d28-4398-b5ed-b2b9004118fe-575be525-86e4-40da-b723-b2b9004afda4.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-65-Profits-Tax-3-Unit-3-to-Unit-4-IBA-CBA.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/8c72e253-fa85-42f2-bec7-b2b90040d05d/18e01cde-ddcf-4593-96b4-b2b90040d062-3d8bb9fa-17ec-46fc-8ba5-b2b9004741fd.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-66-Profits-Tax-3-Unit-5-Illustration.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b78cff15-060a-4557-970f-b2b9004079c3/40f5787b-d76a-40c0-ba15-b2b9004079cd-545fad02-ad71-438e-9286-b2b9004f2d50.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-67-Profits-Tax-3-Unit-6-Enhanced-1512-Q6.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/fcc23fc9-2f98-48f7-bb00-b2b9004082c7/07d0c9d6-a434-4e2c-b128-b2b9004082d1-c1543ed2-b083-425d-a772-b2b900569cb8.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-68-FIHV.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/4191d04e-508b-47ac-8472-b2b900408f13/92862e21-ded5-48de-96a2-b2b900408f18-9cd68d7a-71ca-43a1-97d7-b2b900450c91.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-69-Tax-Planning-1-Unit-2-s61B-Type-II-service-co.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/545afa1a-dd68-48a2-b4a4-b2b900406dbd/c6ef2797-146f-456f-a343-b2b900406dc6-fd8e5a95-fee5-4194-a1f6-b2b9004c6341.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-70-Tax-Planning-1-Unit-3-Share-deal-Asset-deal.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/cb6e2d4a-2d31-4306-a5a0-b2b900405b7f/5ab0f20d-a7c0-4b2a-b882-b2b900405b84-9042eb04-877b-40d3-b6c5-b2b9004383d8.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-71-Tax-Planning-1-Unit-4-Ethics.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/1b138abb-79fe-45a1-a54f-b2b9003ed86e/f12ad092-47b5-4a81-bae3-b2b9003ed876-56531891-652f-404c-8577-b2b90057c1d0.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-72-China-Tax-VAT-CT.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/4e2646dc-9857-4989-8aa5-b2b90055af61/229535e2-aeeb-4d19-87bb-b2b90055af6b-9d9ab14d-8cd8-4129-969b-b2b9005e141f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-73-China-Tax-CIT.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/007da34a-8164-4cc7-82d9-b2b9004043c4/ede1494f-3288-4ede-8256-b2b9004043cd-abc2ece6-7ea5-46ec-b097-b2b900423a13.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-74-Double-Tax-Agreements-Introduction.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/2c8ed739-76b8-4c3e-87a2-b2b9003ed810/b4061ad2-b861-484d-a07d-b2b9003ed81b-575271b6-b43e-4209-a245-b2b9005bef3e.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-75-Double-Tax-Agreements-HK-China.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7aa5677e-85a9-49b7-94eb-b2b9003ed84b/059d54aa-d5d9-494b-b7db-b2b9003ed854-0c383aa4-94c5-4af9-8a71-b2b900469662.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-76-Transfer-Pricing-Unit-1-to-Unit-2-TP-Rules.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/622c4b4a-65ac-4ac1-8b82-b2b9003f1630/fe16be01-485b-489b-8611-b2b9003f1637-f65c265d-b66c-4fd1-af25-b2b900449cf1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-77-Transfer-Pricing-Unit-3-to-Unit-5-TP-Doc-CbC-APA.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e7286b57-6c0f-4b2d-bc5d-b2b9003f43a9/4266598d-afd6-439d-8334-b2b9003f43b3-92bc6e0e-3cd2-4e0f-8643-b2b90042d3ca.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-78-Midmap.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/66a4f0da-2fe2-433c-9cb2-b2b9003ed88a/0024dda4-1ab7-44c2-a7fd-b2b9003ed892-cab836b4-dd4c-4bd1-9ae8-b2b9004f8440.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-79PP-Profits-Tax-New-2106-Case.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/525ab0fc-2541-4d45-af4d-b2ce00be64a9/7685056a-e5b5-41a3-ba29-b2ce00be64b3-3ec34cc0-e300-4662-bd0e-b2ce00d7099d.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-80PP-Profits-Tax-Pilot-Case.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/20ca9bc3-7a8a-4614-b33d-b2ce00ca9d97/e080d193-8c60-4b89-a478-b2ce00ca9da1-388b1ede-207f-4500-960f-b2ce00d5f8f1.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-81PP-Profits-Tax-New-2112-Case.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/0d50f6de-26b2-402b-a22f-b2ce00ca0c4b/8a9f963d-ee1f-4b50-82e1-b2ce00ca0c51-9681d59e-820f-4d54-b7a3-b2ce00da89e8.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-82PP-Profits-Tax-New-2206-Case.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/5852682f-6209-4c53-b407-b2ce00ca5042/ba27f0ce-e02b-451c-bed4-b2ce00ca5049-2359d097-c4d8-4a46-b810-b2ce00db9c2f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-83-Property-Tax-Unit-1-s5.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/fa910606-34fc-4626-a0d1-b2ce00495f46/5e330cf9-bae3-4ec3-a889-b2ce00495f53-92702b5d-186e-4b64-982b-b2ce004e3be7.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-84-Property-Tax-Unit-2-exemption-misc.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/f442db62-0d29-477e-b878-b2ce00c9d2d9/987f5ea5-2246-40f3-84da-b2ce00c9d2de-c500c0ed-5a84-4647-89b6-b2ce00cf8e98.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-85-Property-Tax-Unit-3-to-4-past-paper-mipmap.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/f8d8cbb2-bfb1-47a6-ad65-b2ce00c94765/1ac1dcb8-ed27-4ba7-9590-b2ce00c9476f-aced2060-e510-4fb9-91dc-b2ce00d0e367.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-86-Personal-Assessment.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/88346b0f-5f58-4f70-ad2c-b2ce00cc393e/77a52e32-5140-4b53-8c4c-b2ce00cc3946-01c0e60b-79be-42f6-a07c-b2ce00d74bdb.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-87-Stamp-Duty-Unit-1-to-Unit-2-Head-1.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d457827c-9394-4e91-ab13-b2ce00bea77e/1167a66d-f54e-4a7a-9b5f-b2ce00bea785-c921b099-cd39-48b1-8b70-b2ce00cb32bd.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-88-Stamp-Duty-2024-syllabus-Introduction.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/8dd80fdf-6055-4396-877e-b2ce00c928ee/77677fc8-251e-4a62-a166-b2ce00c928f6-56e2f2c4-fcde-4dca-a01e-b2ce00cc261d.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-89-Stamp-Duty-2024-syllabus-Single-Residential-Property.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/1de29cf2-9918-4a75-914b-b2ce00c90380/1940be6f-d6a8-47d8-8964-b2ce00c90385-08de9eb1-34fa-4e92-9cf6-b2ce00cb80d8.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-90-Stamp-Duty-2024-syllabus-Exchange-of-Properties.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d85c9165-e2a0-4578-9506-b2ce00be05c4/abe12270-9bd1-4c9d-916d-b2ce00be05c8-93b1ee9b-1f06-4151-a3e3-b2ce00c1185f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-91-Stamp-Duty-2024-syllabus-Close-relatives.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a644a3be-35f2-419f-8b5b-b2ce00bef020/dcb5e3bc-a05e-427c-881b-b2ce00bef02c-142852ab-dfa9-4b1b-ba1a-b2ce00ca2844.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-92-Stamp-Duty-2024-syllabus-Change-of-Residential-Property.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/062eee54-6409-4ea9-a700-b2ce00be556b/3fbba249-0fde-408b-8c19-b2ce00be5575-579bd450-9bb3-43ca-aab1-b2ce00c1f413.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-93-Stamp-Duty-2024-syllabus-SSD-BSD.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b8c4f959-0dd8-4aea-8a7d-b2ce00bda47d/07231ec1-92d6-4fb5-ae9d-b2ce00bda48e-ce95b1c1-a13c-4484-b56e-b2ce00c31046.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-94-Stamp-Duty-Talent-Attraction-Measures.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7655ee03-adb0-4351-98fc-b2ce00bf32f3/9208264a-14a6-42a4-a5d1-b2ce00bf3306-30df6daa-ef6b-429f-bbee-b2ce00ca8dd3.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-95-Stamp-Duty-Unit-5-Head-1-2.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/6698e95d-bf01-4b4d-8314-b2ce00bab1d1/dea4647c-f08e-43a7-99a6-b2ce00bab1db-98c17619-0f81-41fe-8f21-b2ce00c27e9f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-96-Stamp-Duty-Unit-6-to-Unit-8-Head-2-to-4-Consideration.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/9bba20e5-ecc8-47ab-b0f5-b2ce00ba4fce/39cf2a4b-d6d3-4dcd-b84b-b2ce00ba4fdb-95cd044a-6801-466a-b2aa-b2ce00c20b2f.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-97-Stamp-Duty-Unit-9-to-Unit-10-SD-Admin.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/31199ebe-ce2e-4a1f-b79b-b2ce00bc20a1/26b38fde-327f-4a87-97b0-b2ce00bc20ac-9a05ea6a-f611-4f11-96d4-b2ce00d2b4dc.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-98-Stamp-Duty-Unit-11-SD-planning.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/1c2766e4-1e91-434b-b932-b2ce00b9d462/528abe3d-0ca1-47f9-8677-b2ce00b9d46d-e5cb35a4-da0b-4259-8919-b2ce00bf48e6.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-99PP-Pty-Tax-PA-SD-New-2106-Q5.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/994345be-68a2-4940-8268-b2ce00cc393b/190707c0-b58e-407a-82d2-b2ce00cc3945-06434ab3-5524-443f-854f-b2ce00d5f5a0.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-100PP-Pty-Tax-PA-SD-Pilot-Q10.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/f30a2e64-b2a3-4dd8-b253-b2ce00cc393a/f39842d2-9271-4fd9-9e77-b2ce00cc3943-07a1f8e1-15e7-4d52-8fa0-b2ce00d4527e.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-101PP-Pty-Tax-PA-SD-Pilot-Q7.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/65a83ad6-3c1b-4cc0-a4f9-b2ce00b9d468/3612c882-e8e2-4e83-936d-b2ce00b9d472-65345c91-655b-4c47-a130-b2ce00bd6cc6.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-102PP-Pty-Tax-PA-SD-New-2112-Q7.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/fb158b7e-69bd-4343-8616-b2ce00b9d467/71d77f90-937f-47d4-ba2a-b2ce00b9d470-27b7c112-3ace-4810-b539-b2ce00be2bba.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-103PP-Pty-Tax-PA-SD-New-2206-Q5.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/62a507f6-91f5-4f3e-aaa1-b2ce00b9d47c/ee3b7445-f3a4-469d-bdde-b2ce00b9d485-920b2b6c-bc40-4ca0-a06b-b2ce00c10465.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-104PP-Pty-Tax-PA-SD-New-2106-Q6.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/0cf223fb-aa44-41e2-be06-b2cf00735d42/e6684fb4-3f0e-44f4-a21a-b2cf00735d4a-21eb5751-ca25-42b3-810f-b2cf0079d527.hls/master.panobf2 -o {app_path()}/M14-Corp-2506-Video-105PP-Pty-Tax-PA-SD-New-2112-Q6.mp4", 
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/40aa5f79-97a0-4938-b786-b2f700369681/efc4cedd-5149-4e2c-a08c-b2f70036968b-0e840624-328c-45fc-8b22-b2fa001e441d.hls/master.panobf2 -o {app_path()}/M14-Final-Mock-Review-Jun-2025.mp4"
]

max_retries = 3  # 最大重试次数
retry_delay = 3  # 重试之间的延迟 gst秒）

# 自定义类，用于将stdout重定向到Tkinter的Text控件


class RedirectText:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, message):
        self.text_widget.insert(END, message)
        self.text_widget.see(END)  # 自动滚动到最后一行

    def flush(self):
        pass  # 兼容sys.stdout的flush方法

# 下载函数


def download_videos():
    for cmd in commands:
        for attempt in range(1, max_retries + 1):
            try:
                # 执行命令并捕获输出
                result = subprocess.run(
                    cmd, shell=True, capture_output=True, text=True)
                output = result.stdout + result.stderr

                # 检查输出以判断下载是否成功
                if "ERROR:" in output:
                    if attempt < max_retries:
                        logging.warning(
                            f"尝试 {attempt} 失败，命令: {cmd}，将在 {retry_delay} 秒后重试...")
                        print(
                            f"尝试 {attempt} 失败，命令: {cmd}，将在 {retry_delay} 秒后重试...")
                        time.sleep(retry_delay)
                    else:
                        logging.error(f"命令 {cmd} 在 {max_retries} 次尝试后仍失败")
                        print(f"命令 {cmd} 在 {max_retries} 次尝试后仍失败")
                elif "has already been downloaded" in output or "100% of" in output:
                    logging.info(f"成功处理: {cmd}，1秒后继续执行")
                    print(f"成功处理: {cmd}，1秒后继续执行")
                    time.sleep(1)  # 延迟一秒执行
                    break
                else:
                    if attempt < max_retries:
                        logging.warning(
                            f"命令 {cmd} 状态不明，将在 {retry_delay} 秒后重试...")
                        print(f"命令 {cmd} 状态不明，将在 {retry_delay} 秒后重试...")
                        time.sleep(retry_delay)
                    else:
                        logging.error(f"命令 {cmd} 在 {max_retries} 次尝试后失败，状态不明")
                        print(f"命令 {cmd} 在 {max_retries} 次尝试后失败，状态不明")
            except Exception as e:
                logging.error(f"处理命令 {cmd} 时发生异常: {e}")
                print(f"处理命令 {cmd} 时发生异常: {e}")
                if attempt < max_retries:
                    time.sleep(retry_delay)
                else:
                    break

# 启动下载的函数，运行在单独的线程中


def start_download():
    thread = threading.Thread(target=download_videos)
    thread.start()
    print(f"开始下载...")


# 创建Tkinter窗口
root = Tk()
root.title("视频下载器")
root.geometry("600x400")

# 添加文本框和滚动条
text_box = Text(root, wrap='word')
text_box.pack(expand=True, fill='both', padx=10, pady=10)
scrollbar = Scrollbar(text_box)
scrollbar.pack(side='right', fill='y')
text_box.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=text_box.yview)

# 重定向sys.stdout到文本框
sys.stdout = RedirectText(text_box)

# 添加按钮
button = Button(root, text="开始下载", command=start_download)
button.pack(pady=10)

# 运行Tkinter主循环
root.mainloop()
