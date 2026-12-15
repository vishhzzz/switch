from app.schemas import PostCreate, PostResponse, PostOut
from sqlalchemy import func
from sqlalchemy.orm import Session
from fastapi import Response, status, HTTPException, Depends, APIRouter
from typing import List, Optional
from app.database import get_db
from app import models, oauth2


router = APIRouter(
    prefix="/posts", #adding prefix helps in writing un-necessary code - route here multiple times, now we just have to write / wherever /posts was written.
    tags=['Posts'] #used to add titles in swagger documentation.
)



@router.get("/", response_model=List[PostOut]) #will cause Error - because we r expecting 1 post and it is returing list of posts. After addind List it will work.
def get_posts(db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] = ""):
    '''
    Retrieving Posts.
    '''
    # RAW SQL
    # cur.execute("""SELECT * FROM posts""") #execute returns the cursor itself, so no need to store it in posts.
    # #print(posts) #this will not print what we want, we need to use dedicated functions which shows the rows.
    # posts = cur.fetchall()


    # RAW SQL cmd -> for counting votes.
    # COUNT(*) would have given us 1 in case of NULL values 
    # posts = db.execute('select posts.*, COUNT(votes.post_id) as votes from posts LEFT JOIN votes ON posts.id=votes.post_id group by posts_id')

    posts = db.query(models.Post, func.count(models.Votes.post_id).label("votes")).join(models.Votes, models.Votes.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
    
    # ORM
    # now it will limit the result and shows all those results.
    # offset will skip 
    # posts = db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
    return posts

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def creating_post(posts: PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    # This line Depends(oauth2....) forces user to be logged in before creating post.
    '''
    Create Posts.
    '''
    # this was without DB
    # posts_dict = posts.dict()
    # posts_dict['id'] = randrange(1, 10000000)
    # my_posts.append(posts_dict)

    # with DB - RAW SQL
    # cur.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING * """, (posts.title, posts.content, posts.published))

    # new_post = cur.fetchone()

    # # still this post will not be saved inside the db, we need to run one more command i.e., commit.
    # conn.commit()

    # ORM
    # assigning individually is little ineffecient
    # new_post = models.Post(title = posts.title, content = posts.content, published = posts.published)

    # posts.dict()
    # → {'title': 'Hello', 'content': 'World', 'published': True, 'rating': None}
    #models.Post(**{'title': 'Hello', 'content': 'World', 'published': True})

    # ** dictionary ko kholke har key-value ko key=value ki tarah function mein bhej deta ha
    
    # # Python isko internally aise padhta hai 👇
    # models.Post(title='Hello', content='World', published=True)

    # print(current_user.email)
    print(current_user.id)

    # here we have user information so simply extract user id from here only.
    # it will set user id to the user who have logged in to db and had generated token.
    new_post = models.Post(user_id=current_user.id, **posts.dict()) #this will unpack and do the same.
    db.add(new_post) # add this entry to DB
    db.commit() # commit into DB
    db.refresh(new_post) #get back the created post, store it into new_post.

    return new_post

@router.get("/{id}", response_model=PostOut)
def get_post(id:int, response:Response, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)): 
    '''
    Retrieving Individual Post
    '''
    # without DB
    # for dic in my_posts:
    #     if dic['id'] == id:
    #         return {'post': dic}

    # raise HTTPException(status.HTTP_404_NOT_FOUND, f"post with id {id} is not present.")

    # with DB - Raw SQL
    # cur.execute("""SELECT * FROM posts WHERE id = %s""", (id,)) #it needs tuple and rejects plain string.
    # post = cur.fetchone()
    
    # ORM
    # post = db.query(models.Post).filter(models.Post.id == id).first() #filter is same as WHERE
    # we can either do one or first.
    # one -> returns the row if found and if its not found then raises the exception - NoResultFound
    # if multiple found --> raises MultipleResultsFound
    # first -> returns the row if found and if not found then returns NONE.
    # if multiple found --> returns the 1st row
    # There is also one more option here: we can use one_or_none()
    # one_or_none -> returns the row if found and if not found then returns NONE.
    # if multiple found --> raises MultipleResultsFound

    post = db.query(models.Post, func.count(models.Votes.post_id).label("votes")).join(models.Votes, models.Votes.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.id==id).first()


    if not post:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"post with id {id} is not present.")
    
    # return {"post_detail": post}
    # we can also return only post and FastAPI would itself serialize and convert it to JSON
    return post


@router.delete("/del_post/{id}", status_code = status.HTTP_204_NO_CONTENT)
def delete_post(id:int, response:Response, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    '''
    Deleting Individual Post
    '''

    # RAW SQL
    # cur.execute("""DELETE FROM posts WHERE id = %s RETURNING *""", (id, ))
    # deleted_post = cur.fetchone()
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()

    # we need post query now and will perform certain operations later
    # right now, no query has been executed, it is .first or .one which will execute the query.
    if post is None: #will check the very 1st occurence of the received results.
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"No post with id {id} found!!!")

    # if user is deleting someone else post, its prohibited.
    if post.user_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail=f"User not allowed to delete this post")

    post_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# NOTE db - session ki ek apni choti si memory hoti h, jb jb hm DB s koi post laate h, session uski ek copy apne paas rkh leta h post= db.query(models.Post).filter(models.Post.id == 5).first()
# ab hmare ps do jgh post 5 h, i. DB - asli wala, ii. Session ki memory m - copy

# PROBLEM
# Whenever we do 'query.delete', ORM just simply sends DELETE command to DB without conveying this to SESSION and hence uske paas jo copy hoti h usme update hi ni ho pata.

# SYNCHRONIZE_SESSION
# memory ka kya krna h???   ---   delete k baad session ki memory ko update krna h ya ni aur kaise.
# synchronize_session=False  ---> Memory ko chodo, kuch mt kro, very fast
# synchronize_session=evaluate ---> Memory m jo bhi objects h, unpr Python m hi WHERE condition check kro aur matching wale hta do 
# synchronize_session=fetch ---> Pehle DB s pucho kon kon s rows delete hue h and exactly whi session s hta do.
# synchronize_session=auto ---> first try evaluate and then try fetch :::: default in sqlalchemy 2.0

# Here in my case, i have used 'synchronize_session=False' becauze my get_db creates a new session for each request, and will close that session upon request completion.
# We r not reading or using again after runing delete, simply returning. Now even if memory contains wrong info its not of any use.
# It would have been an issue if after deleting, on that request only i am using that post only.


# DELETE - 2 ways
# 1. query s delete -- jo upr kr rhe h
# 2. object s delete 
# post = db.query(models.Post).filter(models.Post.id == id).first()
# db.delete(post) ---> now we r informing session about delete.


@router.put("/{id}", response_model=PostResponse)
def update_post(id:int, post:PostCreate, db: Session=Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    '''
    Updating Post
    '''
    # cur.execute("""UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *""", (post.title, post.content, post.published, id,))
    # updated_post = cur.fetchone()
    # conn.commit()

    updated_post = db.query(models.Post).filter(models.Post.id == id)

    updated_post_first = updated_post.first()

    if not updated_post_first:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found.")

    if updated_post_first.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User not authorised.")

    # pass items as dictionary
    # updated_post.update({'title': '6th post', 'content': 'This is my 6th post.'}, synchronize_session=False)
    # or
    updated_post.update(post.dict(), synchronize_session=False)

    db.commit()

    # return {'message': 'successfulllll'}
    # or
    return updated_post.first()
