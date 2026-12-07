package top.zhaizz.client.converter;

import top.zhaizz.pojo.entity.Episode;
import top.zhaizz.pojo.entity.Subject;
import top.zhaizz.pojo.entity.SubjectRelation;
import top.zhaizz.pojo.vo.subject.EpisodeVO;
import top.zhaizz.pojo.vo.subject.SubjectListVO;
import top.zhaizz.pojo.vo.subject.SubjectRelationVO;
import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

public class SubjectConverter {

    private SubjectConverter() {}

    public static SubjectListVO toSubjectListVO(Subject entity) {
        if (entity == null) return null;
        SubjectListVO vo = new SubjectListVO();
        vo.setId(entity.getId());
        vo.setName(entity.getName());
        vo.setNameCn(entity.getNameCn());
        vo.setImage(entity.getImage());
        vo.setScore(entity.getScore());
        vo.setRank(entity.getRank());
        vo.setEps(entity.getEps());
        vo.setAirDate(entity.getAirDate());
        vo.setType(entity.getType());
        vo.setAirWeekday(entity.getAirWeekday());
        vo.setCollectionTotal(entity.getCollectionTotal());
        return vo;
    }

    public static EpisodeVO toEpisodeVO(Episode entity) {
        if (entity == null) return null;
        EpisodeVO vo = new EpisodeVO();
        vo.setId(entity.getId());
        vo.setSubjectId(entity.getSubjectId());
        vo.setType(entity.getType());
        vo.setSort(entity.getSort());
        vo.setName(entity.getName());
        vo.setNameCn(entity.getNameCn());
        vo.setDuration(entity.getDuration());
        vo.setAirdate(entity.getAirdate());
        vo.setDescription(entity.getDescription());
        vo.setStatus(computeStatus(entity.getAirdate()));
        return vo;
    }

    private static String computeStatus(LocalDate airdate) {
        if (airdate == null) return "NA";
        LocalDate today = LocalDate.now();
        if (airdate.isBefore(today)) return "Air";
        if (airdate.isEqual(today)) return "Today";
        return "NA";
    }

    public static List<EpisodeVO> toEpisodeVOList(List<Episode> episodes) {
        if (episodes == null) return List.of();
        return episodes.stream().map(SubjectConverter::toEpisodeVO).collect(Collectors.toList());
    }

    public static SubjectRelationVO toSubjectRelationVO(SubjectRelation relation, Subject relatedSubject) {
        if (relation == null || relatedSubject == null) return null;
        return new SubjectRelationVO(
                relation.getRelation(),
                toSubjectListVO(relatedSubject)
        );
    }

    public static top.zhaizz.pojo.vo.subject.SubjectBatchItemVO toBatchItemVO(Subject subject) {
        if (subject == null) return null;
        var item = new top.zhaizz.pojo.vo.subject.SubjectBatchItemVO();
        item.setId(subject.getId());
        item.setName(subject.getName());
        item.setNameCn(subject.getNameCn());
        item.setImage(subject.getImage());
        item.setScore(subject.getScore());
        item.setRatingTotal(subject.getRatingTotal());
        item.setCollectionTotal(subject.getCollectionTotal());
        item.setAirDate(subject.getAirDate());
        item.setType(subject.getType());
        item.setNsfw(subject.getNsfw());
        item.setActive(Integer.valueOf(1).equals(subject.getImportStatus()));
        return item;
    }

}
