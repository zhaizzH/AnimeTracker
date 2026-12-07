package top.zhaizz.pojo.vo;

import org.junit.jupiter.api.Test;
import top.zhaizz.pojo.vo.subject.SubjectDetailVO;
import top.zhaizz.pojo.vo.tag.TagVO;
import top.zhaizz.pojo.vo.user.UserVO;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class DataSemanticsTest {

    @Test
    void comparesAllOwnFieldsForEquality() {
        LocalDateTime createdAt = LocalDateTime.of(2026, 1, 2, 3, 4, 5);
        UserVO left = user(1L, "alice", createdAt);
        UserVO right = user(1L, "alice", createdAt);
        assertEquals(left, right);
        assertEquals(left.hashCode(), right.hashCode());

        right.setNickname("changed");
        assertNotEquals(left, right);
    }

    @Test
    void keepsNullableFieldsComparable() {
        UserVO left = new UserVO();
        UserVO right = new UserVO();
        assertEquals(left, right);
        assertEquals(left.hashCode(), right.hashCode());

        right.setEmail("a@example.com");
        assertNotEquals(left, right);
    }

    @Test
    void exposesBoxedBooleanThroughGetPrefix() {
        UserVO vo = new UserVO();
        vo.setEnabled(Boolean.FALSE);
        assertEquals(Boolean.FALSE, vo.getEnabled());
        vo.setEnabled(Boolean.TRUE);
        assertEquals(Boolean.TRUE, vo.getEnabled());
    }

    @Test
    void keepsGeneratedToStringShape() {
        UserVO vo = user(7L, "bob", null);
        String text = vo.toString();
        assertTrue(text.contains("username=" + "bob"), text);
        assertTrue(text.contains("id=7"), text);
    }

    @Test
    void comparesListFieldsByContent() {
        SubjectDetailVO left = new SubjectDetailVO();
        SubjectDetailVO right = new SubjectDetailVO();
        left.setTags(new ArrayList<>(List.of(tag(1L, "科幻"))));
        right.setTags(new ArrayList<>(List.of(tag(1L, "科幻"))));
        assertEquals(left, right);
        assertEquals(left.hashCode(), right.hashCode());

        right.setTags(new ArrayList<>(List.of(tag(2L, "日常"))));
        assertNotEquals(left, right);
    }

    @Test
    void includesInheritedFieldsForSubjectDetailEquality() {
        SubjectDetailVO left = new SubjectDetailVO();
        SubjectDetailVO right = new SubjectDetailVO();
        left.setBangumiId(100);
        right.setBangumiId(100);
        assertEquals(left, right);

        left.setName("继承字段差异");
        assertNotEquals(left, right);
    }

    @Test
    void refusesEqualityAcrossIncompatibleTypes() {
        SubjectDetailVO detail = new SubjectDetailVO();
        assertFalse(detail.equals("not-a-subject"));
        assertFalse(detail.equals(null));
    }

    private static UserVO user(Long id, String username, LocalDateTime createdAt) {
        UserVO vo = new UserVO();
        vo.setId(id);
        vo.setUsername(username);
        vo.setCreatedAt(createdAt);
        return vo;
    }

    private static TagVO tag(Long id, String name) {
        TagVO vo = new TagVO();
        vo.setId(id);
        vo.setName(name);
        return vo;
    }
}
