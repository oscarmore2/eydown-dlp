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
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/3f1c1a0d-5afe-4132-a526-b2dc00bb2f39/1250ccd6-9997-46a6-b7e3-b2dc00bb2f41-1b3fd7e4-0bef-43d9-a94c-b2dc00cef78f.hls/master.panobf2 -o {app_path()}/QP-M12-Hot-Topics-review-video.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e32cf184-278b-4643-b191-b29c0031fc01/5d264424-818a-494f-8d1c-b29c0031fc09-27ece41a-8f67-4b69-99d7-b29c003ef1de.hls/master.panobf2 -o {app_path()}/1-INTRODUCTION-pages-i-to-xi.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7d2a7f68-47c4-4379-a5bd-afce0056e5fd/a510ae66-ed75-4e19-a6fa-afce0056e609-fc3da841-e4db-4b42-8d31-afcf009455e6.hls/master.panobf2 -o {app_path()}/2-Chapter-1-Part-1-pages-1-1-to-1-12.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/c3ce4ee9-7652-424e-929c-afce005c144b/e4281604-2eb8-45e9-ae51-afce005c1453-dc1bf92d-649c-434c-afc0-afcf009546b7.hls/master.panobf2 -o {app_path()}/3-Chapter-1-Part-2-pages-1-13-to-1-23.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e9d45701-7874-4a50-b81d-b13000939a85/aeeb450a-d783-4ca1-a94a-b13000939a8f-c2ad976f-3c7e-45db-b57d-b130009ef2b3.hls/master.panobf2 -o {app_path()}/4-Chapter-1-Part-3-pages-1-24-to-1-36.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/c63932e5-6778-4197-a5f1-b29c0031fca3/831655fe-c8ad-425a-8f52-b29c0031fca9-1ccabc6f-4544-4dca-92d5-b29c007a0051.hls/master.panobf2 -o {app_path()}/5-Chapter-1-Part-4-pages-1-37-to-1-46.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/da44d541-200f-45fe-b3ce-b29c00798023/fcaf3fb7-c293-4954-bae4-b29c0079802d-6bbb1e5c-8917-4b3d-be3b-b29c00836b6e.hls/master.panobf2 -o {app_path()}/6-Chapter-1-Part-5-pages-1-47-to-1-50.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/dcf0c8f3-54db-4aa8-bc25-afce0056e5df/416642d6-a782-416a-a44d-afce0056e5ea-157e900f-ffae-44e4-8fd1-afcf0093b3d7.hls/master.panobf2 -o {app_path()}/7-Chapter-2-Part-1-pages-2-1-to-2-11.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e235b610-bfb2-48f8-bf37-afcf0092eb11/f94dcb17-0d48-4d93-8f13-afcf0092eb1c-13731adc-b602-4264-9960-afcf00a7ea44.hls/master.panobf2 -o {app_path()}/8-Chapter-2-Part-2-pages-2-12-to-2-19.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e6f68669-1510-4055-8aef-afcf00940dcd/65e2cae6-9469-440b-a710-afcf00940dd8-669a4dba-f160-47bd-8445-afcf00a80a45.hls/master.panobf2 -o {app_path()}/9-Chapter-15-Part-1-pages-15-1-to-15-6.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/be3646d4-08cd-4e3b-8406-b13000939a58/ec5c7962-68de-4868-b2c0-b13000939a60-5ced2127-0e98-4d5c-a2e5-b13000a09305.hls/master.panobf2 -o {app_path()}/10-Chapter-15-Part-2-pages-15-7-to-15-17.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b84c112f-2409-410e-943b-b28b0087f036/0ad471c9-232b-4d6d-9969-b28b0087f03e-c15bba24-5857-4cb4-a3b8-b28b009cb7c0.hls/master.panobf2 -o {app_path()}/11-Chapter-8-Part-1-pages-8-1-to-8-11.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e14cfdf5-4cc3-480a-b833-b28b0087f093/23d34be7-1f1c-46d4-a2ce-b28b0087f0a3-8b587de1-9c85-4aa2-8e25-b28b009ceeb8.hls/master.panobf2 -o {app_path()}/12-Chapter-8-Part-2-pages-8-12-to-8-24.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a5832def-8f25-40a6-b7e4-b28b0087f05a/8393c618-d97f-4e94-823e-b28b0087f064-de769e14-8c51-4e8f-bf3d-b28b009d146d.hls/master.panobf2 -o {app_path()}/13-Chapter-8-Part-3-pages-8-25-to-8-28.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/46bc7432-dc3e-4d6a-9fd6-b1300096f273/6675871d-8ef6-4e0b-a509-b1300096f279-7be4f161-9a19-4c7f-8da4-b13000a6e769.hls/master.panobf2 -o {app_path()}/14-Chapter-3-Part-1-pages-3-1-to-3-9.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/74cde63d-9421-4bf9-906b-afcf00919a5a/9fae0de4-4afa-49ff-99ad-afcf00919a63-5dc30313-f0d6-4655-afd0-afcf00aa06f6.hls/master.panobf2 -o {app_path()}/15-Chapter-3-Part-2-pages-3-10-to-3-14.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/4720f42d-b0c7-40ac-8631-afcf0090a61c/2f9a4c83-d991-4eda-89c5-afcf0090a625-19fe3d0e-738b-40ed-a348-afcf00a90871.hls/master.panobf2 -o {app_path()}/16-Chapter-3-Part-3-pages-3-15-to-3-19.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/1283d20a-0008-4da9-85ec-afcf00907dc3/43a58a9d-7386-4dbe-9aa5-afcf00907dcc-f63c82ea-7ffd-4c39-baf3-afcf00aa37d6.hls/master.panobf2 -o {app_path()}/17-Chapter-3-Part-4-pages-3-20-to-3-25.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a651dddb-68be-4e1c-bb00-b28e0095e0b5/ef6c5eab-1416-41c7-b52d-b28e0095e0b9-f028912d-31b0-4573-8a82-b28e00a8fbe3.hls/master.panobf2 -o {app_path()}/18-Chapter-3-Part-5-pages-3-26-to-3-31.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/9e09cc9b-0627-4ddf-bca0-b28e0095e08d/b88226e7-1be7-4c6d-b8f5-b28e0095e094-2533b7e0-17f1-4f98-9007-b28e00a93966.hls/master.panobf2 -o {app_path()}/19-Chapter-3-Part-6-pages-3-32-to-3-38.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/f4ff681f-6fb4-4ac9-a32e-b28e0095e027/c950342a-1a45-4550-abeb-b28e0095e02c-c5a6c34e-cbaf-4e24-91a5-b28e00a959a7.hls/master.panobf2 -o {app_path()}/20-Chapter-3-Part-7-pages-3-39-to-3-45.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/6a0366ab-20c1-4e9b-9366-b28e0095e05f/af292ea9-745d-4e92-8045-b28e0095e069-b3fa5693-94dd-44b2-afd8-b28e00a97e3e.hls/master.panobf2 -o {app_path()}/21-Chapter-3-Part-8-pages-3-46-to-3-52.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/50dd9967-caa6-4f14-8017-b29900251257/d73485dc-2e73-4e7b-ad42-b2990025125b-bccdd4df-63b9-4248-81c5-b29c003300cb.hls/master.panobf2 -o {app_path()}/22-Chapter-3-Part-9-pages-3-53-to-3-63.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/19fb8885-a0ef-4dba-86c7-b2990025127a/980efed4-7082-45ce-b887-b29900251281-064f65bd-0a5d-4025-a9d6-b29c00331adf.hls/master.panobf2 -o {app_path()}/23-Chapter-3-Part-10-pages-3-64-to-3-78.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/bed90938-cada-4ff6-8abc-afd2009f0514/3b963dc7-422f-45d8-b03f-afd2009f051e-bae8675f-9058-460d-a2b4-afd300498a85.hls/master.panobf2 -o {app_path()}/24-Chapter-4-Part-1-pages-4-1-to-4-10.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7745c634-04d9-4ae9-b7aa-afd2009f0520/2203f064-c3ec-47f7-a885-afd2009f0528-b9dd60bd-e1ad-447d-bd50-afd30049c401.hls/master.panobf2 -o {app_path()}/25-Chapter-4-Part-2-pages-4-10-to-4-18.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/be85be1d-cb3b-48e5-8d3a-afed00b9535d/ea40a1c9-3d35-4be2-8744-afed00b95366-22bbb3b1-ca72-43aa-bedd-afed00e41284.hls/master.panobf2 -o {app_path()}/26-Chapter-4-Part-3-pages-4-19-to-4-24.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d7a6fbb5-b0ca-4474-9d42-afed00b95367/39f340e5-b2b4-4269-93d4-afed00b95371-42d36e91-2157-4641-97da-afed00e459d4.hls/master.panobf2 -o {app_path()}/27-Chapter-5-Part-1-pages-5-1-to-5-6.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b0a41169-efdb-4744-9d5f-b28b0087f00b/0c1b87d5-fac8-4594-bf61-b28b0087f014-908e43d3-609c-481d-b4bd-b28b009d3fba.hls/master.panobf2 -o {app_path()}/28-Chapter-5-Part-2-pages-5-7-to-5-20.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/8d421345-3545-48d0-8571-afed00bfe7c2/eefb15c8-0d86-45f1-ac36-afed00bfe7cb-512dc0c7-063d-4d5e-83c3-afed00fd70b7.hls/master.panobf2 -o {app_path()}/29-Chapter-6-Part-1-pages-6-1-to-6-10.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/461012b1-ea10-4839-8d72-afed00b95365/c29dd92c-2931-4d00-83f0-afed00b9536e-5bdb89e8-e585-4168-9266-afed00e4ccf0.hls/master.panobf2 -o {app_path()}/30-Chapter-6-Part-2-pages-6-11-to-6-20.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/9e4cb2fb-2461-4b6d-a9e1-b13000967f57/b17309bc-4a1c-4ff4-ac10-b13000967f5a-c2c57c85-403b-4692-b8e0-b131006fe98c.hls/master.panobf2 -o {app_path()}/31-Chapter-6-Part-3-pages-6-21-to-6-29.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7c577e11-d8e1-4a82-8e13-b13000967f2f/6a72a307-adc4-441f-98d3-b13000967f34-9106e1da-af4c-4f12-956a-b13000a775d7.hls/master.panobf2 -o {app_path()}/32-Chapter-6-Part-4-pages-6-30-to-6-35.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/aacf741a-ae80-478e-84cf-afee0004ec75/acf73ab4-1bbb-44c6-81bc-afee0004ec7b-8ae499ef-3ba6-4908-8ba2-afee00165472.hls/master.panobf2 -o {app_path()}/33-Chapter-7.I-Part-1-pages-7.I-1-to-7.I-6.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a23ef11f-907f-4942-b295-b15300ad808f/c2616e1e-2b02-47b8-a950-b15300ad8098-ecad65cc-5484-4534-93c4-b15300b63cc5.hls/master.panobf2 -o {app_path()}/34-Chapter-7.I-Part-2-pages-7.I-7-to-7.I-11.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/8126ca27-34c6-4f6e-b7de-afee000858a0/0cfca1ea-853b-4744-8f51-afee000858a7-17716f7a-a804-459e-a2ec-afee001567c8.hls/master.panobf2 -o {app_path()}/35-Chapter-7.I-Part-3-pages-7.I-12-to-7.I-19.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e73fc020-eb1f-4fc9-adb4-afee00070b13/0dbab28e-8bab-4f65-92d7-afee00070b1a-d0ed90ad-72f1-4857-b2b7-afee0016975e.hls/master.panobf2 -o {app_path()}/36-Chapter-7.I-Part-4-pages-7.I-20-to-7.I-24.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/2b0fbc78-2f48-4f8d-ae77-afee0004ecfd/94d5246f-1e5c-4909-9b4d-afee0004ed05-471ee118-a217-4657-8af3-afee00150349.hls/master.panobf2 -o {app_path()}/37-Chapter-7.I-Part-5-pages-7.I-25-to-7.I-33.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7714de5e-3782-42b4-9155-afea00428d9e/571a922a-890b-45fc-b4ff-afea00428da7-dcbe228c-4860-4579-8740-afea00fd1891.hls/master.panobf2 -o {app_path()}/38-Chapter-7.I-Part-6-pages-7.I-34-to-7.I-39.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/a0a64dc9-62da-4ace-9c33-afea00428da0/9d1080de-8c72-48b8-a158-afea00428da7-bee9eda1-5fc1-4930-9589-afea00fda7ef.hls/master.panobf2 -o {app_path()}/39-Chapter-7.I-Part-7-pages-7.I-40-to-7.I-46.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/d6e70b99-36f8-4524-8ab2-afea00428da6/513b72da-96cb-42f4-b426-afea00428daf-574854c5-7133-4794-9d03-afea00fd8cce.hls/master.panobf2 -o {app_path()}/40-Chapter-7.I-Part-8-pages-7.I-47-to-7.I-55.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7ee00978-2418-4b4d-a468-b299002511ff/66f4eb8b-2257-4bd3-b366-b29900251206-91272eff-39ca-472b-b767-b29c00328dd1.hls/master.panobf2 -o {app_path()}/41-Chapter-7.1-Part-9-pages-7.1-56-to-7.1-63.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/fd1d35fb-798b-44d8-9eda-b29c0031fc6a/cc820968-6301-41bd-b0ca-b29c0031fc71-3c0b0a41-8de7-4844-b0af-b29c007a1cd1.hls/master.panobf2 -o {app_path()}/42-Chapter-7.1-Part-10-pages-7.1-64-to-7.1-74.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/de7675c7-8ed5-4ed1-8353-afea0047ba49/78414ea7-0148-4a53-9e1b-afea0047ba53-5253a1db-b053-46f0-8bc8-afea00fbc227.hls/master.panobf2 -o {app_path()}/43-Chapter-7.II-Part-1-pages-7.II-1-to-7.II-9.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/c32dd6c1-f45e-4a1f-a511-afea0047b6ec/0c96230a-e6d9-4c45-9674-afea0047b6f8-03638f33-49a4-4321-892f-afea00fbfb0c.hls/master.panobf2 -o {app_path()}/44-Chapter-7.II-Part-2-pages-7.II-10-to-7.II-18.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/6f08ce2c-9955-45b4-97ce-afea00461c2d/3015d7e4-2755-4be8-b4cc-afea00461c34-683ca5a2-71eb-475d-8df7-afea00fc6056.hls/master.panobf2 -o {app_path()}/45-Chapter-7.II-Part-3-pages-7.II-19-to-7.II-22.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/2e7d3b04-6bc3-4f4a-8fe3-afec0086934e/eb9ed1d6-b850-4104-adfe-afec00869357-b6fe7af8-1daa-4c56-94d2-afed00b60087.hls/master.panobf2 -o {app_path()}/46-Chapter-9-Part-1-pages-9-1-to-9-11.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/5afc11d2-e7b0-45a9-b013-afec00869352/502c58ec-5d4a-49b6-9288-afec0086935b-4e174a4d-2429-45cf-8ccd-afed00b5bc8a.hls/master.panobf2 -o {app_path()}/47-Chapter-9-Part-2-pages-9-12-to-9-31.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/df812d3a-dbbe-475b-83a5-afec008bc2c2/2e36c29d-ea4f-4a7f-ab57-afec008bc2cd-ab95aac0-b406-4ae2-86d8-afed00b5850a.hls/master.panobf2 -o {app_path()}/48-Chapter-9-Part-3-pages-9-32-to-9-38.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7cceb789-1659-403e-925b-afec008685a8/1d3ad040-a7d5-49b0-b1ef-afec008685b0-32e3d8dd-5184-446f-9229-afed00b65180.hls/master.panobf2 -o {app_path()}/49-Chapter-13-Part-1-pages-13-1-to-13-11.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/9f778765-c704-4943-b58c-b15000a5bd00/83132064-1e62-4893-9759-b15000a5bd04-c91305c1-3cfb-4288-9282-b15300aa9a59.hls/master.panobf2 -o {app_path()}/50-Chapter-13-Part-2-pages-13-12-to-13-21.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/69cf14ff-3da8-419b-89f3-b15000a5bcd7/97811ae9-077b-4796-bf14-b15000a5bcdc-1843ca04-93dd-461a-856c-b15300b6bbe5.hls/master.panobf2 -o {app_path()}/51-Chapter-10-Part-1-pages-10-1-to-10-9.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/6f9c88aa-b70a-4cac-bf90-b15000a5bc86/80536253-40bc-4c7f-acba-b15000a5bc8f-8a4d8717-d911-46cc-8fec-b15300b6e9c6.hls/master.panobf2 -o {app_path()}/52-Chapter-10-Part-2-pages-10-10-to-10-20.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e554279b-ce37-4f8e-9393-b15000a5bcb1/33353279-35dd-4f36-ad63-b15000a5bcb6-cc772fa6-3129-4c8b-82b0-b15300b70958.hls/master.panobf2 -o {app_path()}/53-Chapter-10-Part-3-pages-10-21-to-10-28.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/9644f3d9-43e9-4c7a-b1a3-b2cd007c60cc/707dc53a-55eb-440f-9c73-b2cd007c60d1-cc1e5182-f3c9-4e50-8733-b2cd007d3fb2.hls/master.panobf2 -o {app_path()}/54-Chapter-11-Part-1-pages-11-1-to-11-9.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/62d522ca-ccae-46f5-8cd1-b2cd007c875a/94a1aae8-faec-4cc6-a0a3-b2cd007c875f-4fe94fe6-44e7-443c-b396-b2cd007d3eef.hls/master.panobf2 -o {app_path()}/55-Chapter-11-Part-2-pages-11-10-to-11-17.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/b41436e0-d1cc-46bf-b681-b2cd007c72df/b63b140b-3655-4220-be14-b2cd007c72e6-728d6c9f-3c4d-4e05-bc96-b2cd007da738.hls/master.panobf2 -o {app_path()}/56-Chapter-11-Part-3-pages-11-18-to-11-22.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/078dded4-3f4f-47bb-b895-b2cd007c7dcc/4ff0ce56-7e29-4968-8c4e-b2cd007c7dd2-2db837d6-e802-45b2-bbcd-b2cd007daa21.hls/master.panobf2 -o {app_path()}/57-Chapter-11-Part-4-pages-11-23-to-11-29.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/488dfad5-4283-4785-b902-b15300a51e1d/22107641-275f-4568-bfff-b15300a51e27-8bae93dd-0161-4339-b214-b15300b7a615.hls/master.panobf2 -o {app_path()}/58-Chapter-12-pages-12-1-to-12-12.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/2f9e3eb5-3b06-46eb-96b4-b2cd007c60a5/2f10b806-4b0c-4679-93a0-b2cd007c60ab-deed79dd-016e-465c-991b-b2cd007e353a.hls/master.panobf2 -o {app_path()}/59-Chapter-14-Part-1-pages-14-1-to-14-15.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/7040ed3c-fe43-46df-82c0-b2cd007d8623/bbae4381-4937-4a63-b5b2-b2cd007d8629-61b0a6d8-3319-40b8-b992-b2cd007e590d.hls/master.panobf2 -o {app_path()}/60-Chapter-14-Part-2-pages-14-16-to-14-26.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e57c6699-6720-4ee0-af1f-b2cd007dc1ea/7d323c31-716b-4b00-8149-b2cd007dc1f0-5cff2a40-10b4-4ba4-9972-b2cd007e83b7.hls/master.panobf2 -o {app_path()}/61-Chapter-16-Part-1-pages-16-1-to-16-12.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/e57c6699-6720-4ee0-af1f-b2cd007dc1ea/7d323c31-716b-4b00-8149-b2cd007dc1f0-5cff2a40-10b4-4ba4-9972-b2cd007e83b7.hls/master.panobf2 -o {app_path()}/62-Chapter-16-Part-2-pages-16-13-to-16-26.mp4",
    f"{yt_dlp_path} https://s-cloudfront.cdn.ap.panopto.com/sessions/ecab7c4d-d369-4d80-8c7b-b2cd007d9105/9f38e57b-7a32-47fd-baff-b2cd007d910c-2be00f20-031c-4422-b35a-b2cd007e9f68.hls/master.panobf2 -o {app_path()}/63-Chapter-16-Part-3-pages-16-27-to-16-38.mp4"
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
