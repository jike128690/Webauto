# -*- coding: utf-8 -*-
"""图片列表组件：预览图 + 翻页 + 全选 + 下载（定位 + 交互知识）。"""

from ..base_component import BaseComponent


class PictureListPanel(BaseComponent):
    """图片区（#picture_centent）：列表分页与批量下载。"""

    # ---- 定位器 ----
    MAIN_SEL = "#picture_centent"           # 图片主区域
    SCREEN_SEL = "#picture_screen"           # 图片预览容器
    SCREEN_IMG_SEL = "#picture_screen_img"   # 当前预览图片
    LIST_BOX_SEL = "#picture_list_box"       # 文件列表（JS 动态生成，行内含复选框）
    FUNC_BOX_SEL = "#pic_func_box"          # 翻页/全选/下载工具条
    PREV_PAGE_SEL = "#pic_up"               # 上一页（<<）
    PAGE_NUM_SEL = "#pic_page_num"           # 当前页码
    PAGE_SPACE_SEL = "#pic_page_space"       # 页码分隔符 /
    ALL_NUM_SEL = "#pic_all_num"             # 总页数（只读）
    NEXT_PAGE_SEL = "#pic_next"             # 下一页（>>）
    CHECK_ALL_SEL = "#pic_allCheck"         # 全选
    DOWNLOAD_SEL = "#pic_down"              # 下载
    ROW_CHECKBOX_SEL = "#picture_list_box input[type=checkbox]"  # 行复选框

    def current_page(self) -> int:
        """读取当前页码。"""
        return int(self.page.locator(self.PAGE_NUM_SEL).input_value())

    def total_pages(self) -> int:
        """读取总页数。"""
        return int(self.page.locator(self.ALL_NUM_SEL).input_value())

    def prev_page(self) -> None:
        """上一页。"""
        with self.action_mark("pic_list.prev_page"):
            self.click(self.PREV_PAGE_SEL)

    def next_page(self) -> None:
        """下一页。"""
        with self.action_mark("pic_list.next_page"):
            self.click(self.NEXT_PAGE_SEL)

    def goto_page(self, page_no: int) -> None:
        """跳转到指定页码（填页码后回车）。"""
        with self.action_mark(f"pic_list.goto_page:{page_no}"):
            self.fill(self.PAGE_NUM_SEL, str(page_no))
            self.press(self.PAGE_NUM_SEL, "Enter")

    def check_all(self) -> None:
        """全选当页图片。"""
        with self.action_mark("pic_list.check_all"):
            self.click(self.CHECK_ALL_SEL)

    def select_row(self, index: int = 0) -> None:
        """勾选列表第 index 行（0 起）的复选框。"""
        with self.action_mark(f"pic_list.select_row:{index}"):
            self.page.locator(self.ROW_CHECKBOX_SEL).nth(index).check()

    def select_first(self) -> None:
        """勾选第一张图片。"""
        self.select_row(0)

    def download(self) -> None:
        """下载已勾选图片。"""
        with self.action_mark("pic_list.download"):
            self.click(self.DOWNLOAD_SEL)

    def preview_src(self) -> str:
        """读取当前预览大图的 src（供断言/存证）。"""
        return self.page.locator(self.SCREEN_IMG_SEL).get_attribute("src") or ""
