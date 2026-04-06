#include<stdio.h>
#include<stdlib.h>

typedef struct sl{
    int data;
    struct sl *next;
}sl;

void insert(sl **ptr);
void sort(sl **ptr);
void display(sl *ptr);

int main(){
    sl *ptr=NULL;
    int ch;
    do{
        printf("1 for insert\n2 for sort\n3 for display\n4 for exit\nenter choice: ");
        scanf("%d",&ch);
        switch(ch){
            case 1:
            insert(&ptr);
            break;
            case 2:
            sort(&ptr);
            break;
            case 3:
            display(ptr);
            break;
            case 4:
            printf("exiting..");
            break;
        }
    }while(ch!=4);
}

void insert(sl **ptr){
    int x;
    sl *p=NULL,*t=*ptr;
    p=(sl*)malloc(sizeof(sl));
    if(p!=NULL){
        printf("enter data: ");
        scanf("%d",&x);
        p->data=x;
        p->next=NULL;
        if((*ptr)==NULL){
            *ptr=p;
        }
        else{
            while(t->next!=NULL){
                t=t->next;
            }
            t->next=p;
        }
    }
    printf("\n");
}

void display(sl *ptr){
    if(ptr==NULL){
        printf("empty\n");
    }
    else{
        while(ptr->next!=NULL){
            printf("%d ",ptr->data);
            ptr=ptr->next;
        }
        printf("%d ",ptr->data);
        printf("\n");
    }
}

void sort(sl **ptr){
    sl *p=*ptr;
    int c=0,t;
    if(p==NULL){
        printf("empty\n");
    }
    else{
        while(p->next!=NULL){
            c+=1;
            p=p->next;
        }
        c+=1;
        for(int i=0;i<c-1;i++){
            p=*ptr;
            for(int j=0;j<c-1-i;j++){
                if(p->data>(p->next)->data){
                    t=p->data;
                    p->data=(p->next)->data;
                    (p->next)->data=t;
                }
                p=p->next;
            }
        }
    }
}