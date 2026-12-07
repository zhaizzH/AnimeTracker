package top.zhaizz.client.converter;

import top.zhaizz.pojo.vo.subject.SubjectListVO;
import top.zhaizz.pojo.vo.collection.UserCollectionSubjectVO;
import top.zhaizz.pojo.vo.collection.UserCollectionVO;

import java.util.List;
import java.util.stream.Collectors;

public class CollectionConverter {

    private CollectionConverter() {}

    public static UserCollectionVO toUserCollectionVO(UserCollectionSubjectVO vo) {
        if (vo == null) return null;
        UserCollectionVO result = new UserCollectionVO();
        result.setId(vo.getId());
        result.setSubjectId(vo.getSubjectId());
        result.setType(vo.getType());
        result.setRate(vo.getRate());
        result.setEpStatus(vo.getEpStatus());

        SubjectListVO subject = new SubjectListVO();
        subject.setId(vo.getSubjectId());
        subject.setName(vo.getName());
        subject.setNameCn(vo.getNameCn());
        subject.setImage(vo.getImage());
        subject.setScore(vo.getScore());
        subject.setEps(vo.getEps());
        subject.setAirDate(vo.getAirDate());
        subject.setAirWeekday(vo.getAirWeekday());
        subject.setType(vo.getSubjectType());
        result.setSubject(subject);

        return result;
    }

    public static List<UserCollectionVO> toUserCollectionVOList(List<UserCollectionSubjectVO> list) {
        if (list == null) return List.of();
        return list.stream()
                .map(CollectionConverter::toUserCollectionVO)
                .collect(Collectors.toList());
    }

    public static UserCollectionVO toSimpleVO(top.zhaizz.pojo.entity.UserCollection entity) {
        if (entity == null) return null;
        UserCollectionVO vo = new UserCollectionVO();
        vo.setId(entity.getId());
        vo.setSubjectId(entity.getSubjectId());
        vo.setType(entity.getType());
        vo.setRate(entity.getRate());
        vo.setEpStatus(entity.getEpStatus());
        return vo;
    }

}
