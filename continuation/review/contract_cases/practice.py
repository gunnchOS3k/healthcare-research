"""Create an answer-free portable exercise with previously frozen fictional inputs."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import run


def make(path):
    run.verify()
    contents = {"design.md":(run.HERE/"design.md").read_bytes(),
                "lesson.md":(run.HERE/"lesson.md").read_text().replace("../../contracts/","").encode()}
    for line in (run.HERE/"inputs.sha256").read_text().splitlines():
        _,relative = line.split("  ",1)
        if "/inputs/" in relative:
            name = relative.split("/contracts/")[-1]
            contents[name] = (run.HERE/relative).read_bytes()
    if len(contents)!=8:
        raise ValueError("Expected exactly six CSV inputs and two teaching notes")
    with ZipFile(path,"x") as archive:
        for name,data in sorted(contents.items()):
            info = ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644<<16
            archive.writestr(info,data)


if __name__=="__main__":
    make(Path(__file__).resolve().parent/"Practice.zip")
