from fastapi import Response, status, HTTPException, Depends, APIRouter
from app import models, oauth2, database, schemas
from sqlalchemy.orm import Session


router = APIRouter(
    prefix="/vote",
    tags=["Votes"]
)

# as prefix is set, so URL is /
@router.post("/", status_code=status.HTTP_201_CREATED)
# as we want some type of data for this route, it makes sense to have a schema which can handle the layout.
def vote(vote: schemas.Votes, db: Session=Depends(database.get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    vote_query = db.query(models.Votes).filter(models.Votes.post_id == vote.post_id, models.Votes.user_id == current_user.id)
    found_votes = vote_query.first()

    # if post itself doesnot exists.?
    post_query = db.query(models.Post).filter(models.Post.id == vote.post_id)
    post = post_query.first()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User voting on a post which does not exists.!!!")

    if vote.vote_dir == 1:
        if found_votes:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User with id {current_user.id} already voted.")
        # if no vote found, we will create a new vote.
        new_vote = models.Votes(post_id=vote.post_id, user_id=current_user.id)
        db.add(new_vote)
        db.commit()
        return {"message": "Successfully added vote"}
    else:
        # we cant delete a vote if its not present.
        if not found_votes:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vote does not exists.")

        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"message": "Vote removed successfully."}